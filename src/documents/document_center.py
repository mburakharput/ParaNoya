"""Local-only, conservative document intake and user-approved salary posting."""
import csv, hashlib, json, re, sqlite3, uuid
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from xml.etree import ElementTree as ET
from src.documents.document_rows import preview_rows
from src.storage.write_transaction import write_transaction

TYPES={'payslip':'Maaş bordrosu','invoice':'Fatura','statement':'Kredi kartı ekstresi','schedule':'Banka ödeme planı','movements':'Hesap hareketleri'}

def migrate_documents(db):
    with db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS imported_documents (
            id INTEGER PRIMARY KEY, profile_id INTEGER NOT NULL REFERENCES profiles(id),
            sha256 TEXT NOT NULL, filename TEXT NOT NULL, doc_type TEXT NOT NULL,
            extracted_json TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(profile_id, sha256));
        CREATE TABLE IF NOT EXISTS document_income_links (
            document_id INTEGER PRIMARY KEY REFERENCES imported_documents(id),
            transaction_id INTEGER NOT NULL UNIQUE REFERENCES transactions(id));
        CREATE TABLE IF NOT EXISTS document_posting_links (
            document_id INTEGER NOT NULL REFERENCES imported_documents(id),
            row_key TEXT NOT NULL,
            transaction_id INTEGER REFERENCES transactions(id),
            purchase_id INTEGER REFERENCES card_purchases(id),
            PRIMARY KEY(document_id,row_key),
            CHECK((transaction_id IS NULL) != (purchase_id IS NULL)));
        ''')

def amount_cents(value):
    s = str(value).replace('₺','').replace('TL','').replace(' ','').strip()
    if ',' in s: s=s.replace('.','').replace(',','.')
    elif s.count('.')>1: s=s.replace('.','')
    try: result=Decimal(s)
    except InvalidOperation: raise ValueError('Belgede geçersiz para değeri')
    if not result.is_finite() or result<=0 or result>Decimal('100000000'):
        raise ValueError('Tutar pozitif ve en fazla 100 milyon TL olmalı')
    return int((result*100).quantize(Decimal('1'),rounding=ROUND_HALF_UP))

def extract(path, *, ocr=False, cancelled=None):
    path=Path(path)
    if path.stat().st_size>15*1024*1024: raise ValueError('Belge 15 MB sınırını aşıyor')
    suffix=path.suffix.lower()
    if suffix=='.xml':
        if len(path.read_bytes())>15*1024*1024: raise ValueError('Belge 15 MB sınırını aşıyor')
        return path.read_text(encoding='utf-8-sig')
    if suffix=='.pdf':
        try: import fitz
        except ImportError: raise RuntimeError('PDF okumak için: py -m pip install pymupdf')
        with fitz.open(path) as doc:
            if doc.is_encrypted: raise ValueError('Şifreli PDF; önce yerel olarak şifresini çözün')
            page_texts=[doc[i].get_text(sort=True) for i in range(min(25,len(doc)))]
            if ocr and any(len(value.strip())<30 for value in page_texts):
                from src.documents.document_ocr import extract_pdf
                return extract_pdf(doc, cancelled=cancelled, page_texts=page_texts)
            return '\n'.join(page_texts)[:200000]
    if suffix in ('.txt','.csv'):
        raw=path.read_bytes()
        for enc in ('utf-8-sig','cp1254','latin-1'):
            try: return raw.decode(enc)[:200000]
            except UnicodeDecodeError: pass
    if suffix=='.xlsx':
        try: from openpyxl import load_workbook
        except ImportError: raise RuntimeError('Excel için: py -m pip install openpyxl')
        wb=load_workbook(path,read_only=True,data_only=True)
        try:
            return '\n'.join(' | '.join(str(v) if v is not None else '' for v in row) for ws in wb.worksheets[:3] for row in ws.iter_rows(min_row=1,max_row=1000,max_col=25,values_only=True))[:200000]
        finally: wb.close()
    if suffix in ('.png','.jpg','.jpeg'):
        if not ocr: raise ValueError('Görsel için OCR seçeneğini etkinleştirin')
        from src.documents.document_ocr import extract_image
        return extract_image(path, cancelled=cancelled)
    raise ValueError('Desteklenmeyen belge formatı')

def parse_ubl_invoice(text):
    """Read explicit UBL-TR fields; never infer an actual payment from an invoice."""
    if re.search(r'<!\s*(?:DOCTYPE|ENTITY)', text, re.I):
        raise ValueError('XML içinde DTD veya varlık tanımı kabul edilmiyor')
    try:
        root=ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError('Geçersiz XML fatura') from exc
    if root.tag!='{urn:oasis:names:specification:ubl:schema:xsd:Invoice-2}Invoice':
        raise ValueError('XML dosyası UBL fatura belgesi değil')
    ns={'cbc':'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2',
        'cac':'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2'}
    def field(selector):
        item=root.find(selector,ns)
        return (item.text or '').strip() if item is not None else ''
    total_node=root.find('cac:LegalMonetaryTotal/cbc:PayableAmount',ns)
    result={'type':'invoice','fields':{},'warnings':[], 'sample':'UBL-TR XML (alan önizlemesi)'}
    fields=result['fields']
    for key,selector in [('invoice_number','cbc:ID'),('ettn','cbc:UUID'),('date','cbc:IssueDate'),
                         ('issuer','cac:AccountingSupplierParty/cac:Party/cac:PartyName/cbc:Name')]:
        v=field(selector)
        if v: fields[key]=v[:150]
    if not fields.get('issuer'):
        name=field('cac:AccountingSupplierParty/cac:Party/cac:PartyLegalEntity/cbc:RegistrationName')
        if name: fields['issuer']=name[:150]
    if total_node is not None and total_node.text:
        currency=total_node.get('currencyID','').strip().upper()
        fields['currency']=currency
        if currency in ('TRY',''):
            try: fields['total']=amount_cents(total_node.text)
            except ValueError: result['warnings'].append('Fatura toplamı geçersiz; elle kontrol edin')
        else:
            result['warnings'].append('TL dışındaki tutar otomatik aktarılmaz; para birimi kontrol edilmeli')
    if fields.get('ettn'):
        try: fields['ettn']=str(uuid.UUID(fields['ettn'])).lower()
        except (ValueError, AttributeError):
            result['warnings'].append('ETTN biçimi geçersiz; belge kimliği doğrulanmalı')
            fields.pop('ettn',None)
    if fields.get('date'):
        try: date.fromisoformat(fields['date'])
        except ValueError:
            result['warnings'].append('Fatura tarihi geçersiz')
            fields.pop('date',None)
    if not fields.get('total'):result['warnings'].append('Fatura toplamı belirlenemedi; tutarı elle doğrulayın')
    if not fields.get('ettn'):result['warnings'].append('Geçerli ETTN bulunamadı')
    return result



def _parse_invoice_text(text):
    """Conservative Turkish invoice text fields; optional hints, never a payment."""
    clean=text.replace('\u00a0',' ').replace('\u202f',' ')
    # Preserve lines; PDF extractors often split labels and their values.
    clean=re.sub(r'[ \t]+',' ',clean)
    fields={};warnings=[]
    def find(pattern):
        match=re.search(pattern,clean,re.I|re.M)
        return match.group(1).strip() if match else None
    total_pattern=r'(?:ödenecek\s+(?:toplam\s+)?tutar|genel\s+toplam|fatura\s+(?:toplamı|tutarı)|vergiler\s+dahil\s+toplam\s+tutar|ödenecek\s+tutar|vergiler\s+dahil\s+tutar|toplam\s+ödenecek|fatura\s+genel\s+toplamı)'
    total_match=re.search(total_pattern+r'\s*[:：=]?\s*(?:₺|TL|TRY|EUR|USD|GBP)?\s*([0-9][0-9., ]{0,24})(?:\s*(?:₺|TL|TRY|EUR|USD|GBP))?',clean,re.I|re.M)
    total=total_match.group(1).strip() if total_match else None
    # Both leading and trailing currency markers count. Never treat an explicit
    # foreign-currency invoice total as TRY even when no separate currency line exists.
    currency_markers=[]
    if total_match:
        matched=total_match.group(0)
        currency_markers=re.findall(r'(?<![A-Z])(?:TRY|TL|EUR|USD|GBP)(?![A-Z])|₺',matched,re.I)
    if total:
        try:fields['total']=amount_cents(total)
        except ValueError:warnings.append('Fatura toplamı geçersiz; elle kontrol edin')
    explicit_markers={'TRY' if v.upper() in ('TL','TRY') or v=='₺' else v.upper() for v in currency_markers}
    if len(explicit_markers)>1:
        fields.pop('total',None)
        warnings.append('Tutar satırında çelişkili para birimleri bulundu; elle kontrol edin')
    elif explicit_markers:
        fields['currency']=next(iter(explicit_markers))
    number=find(r'(?:fatura\s*(?:numarası|no(?:su)?|numara)|belge\s*(?:numarası|no(?:su)?)|fatura\s+seri\s*/\s*sıra\s+no)\s*[:：#=]?\s*([A-Z0-9][A-Z0-9/-]{2,40})\b')
    if number:fields['invoice_number']=number
    issuer=find(r'(?:satıcı|firma|düzenleyen|ticaret\s+unvanı|satıcı\s+ünvanı|satıcı\s+unvanı)\s*[:：=]\s*([^\r\n]{2,100})')
    if issuer:fields['issuer']=issuer[:100]
    day=find(r'(?:fatura|belge|düzenleme)\s*tarihi\s*[:：=]?\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4}|\d{4}-\d{2}-\d{2})')
    if day:
        try:
            from datetime import datetime
            if re.fullmatch(r'\d{4}-\d{2}-\d{2}',day):fields['date']=date.fromisoformat(day).isoformat()
            else:fields['date']=datetime.strptime(day.replace('/','.').replace('-','.'),'%d.%m.%Y').date().isoformat()
        except ValueError:warnings.append('Fatura tarihi geçersiz; kontrol edin')
    identity=find(r'\bETTN\s*[:：=]?\s*([0-9a-fA-F-]{36})\b')
    if identity:
        try:fields['ettn']=str(uuid.UUID(identity)).lower()
        except ValueError:warnings.append('ETTN geçersiz; kontrol edin')
    # No currency conversion and no foreign-currency bookkeeping.
    currency=find(r'(?:para\s+birimi|döviz\s+cinsi)\s*[:：=]?\s*(TRY|TL|EUR|USD|GBP)\b')
    if currency:
        parsed_currency='TRY' if currency.upper()=='TL' else currency.upper()
        if fields.get('currency') and fields['currency']!=parsed_currency:
            fields.pop('total',None)
            warnings.append('Faturada çelişkili para birimleri var; elle kontrol edin')
        fields['currency']=parsed_currency
    if fields.get('currency') not in (None,'TRY'):
        fields.pop('total',None)
        warnings.append('TL dışındaki fatura toplamı finans kaydına önerilmez')
    if 'total' not in fields:warnings.append('Fatura toplamı belirlenemedi; tutarı elle doğrulayın')
    return fields,warnings

def parse(text,typ):
    if typ not in TYPES: raise ValueError('Belge türü geçersiz')
    result={'type':typ,'fields':{},'warnings':[],'sample':text[:1200]}
    patterns={
      'payslip':{'net':r'(?:ödenecek\s+net|net\s+(?:ödenecek|maaş|ücret|tutar)|ele\s+geçen)\s*[:=]?\s*(?:TL\s*)?([\d.,]+)', 'period':r'(?:dönem|maaş\s+ayı)\s*[:=]?\s*(\d{2}[./-]\d{4}|\d{4}[./-]\d{2})'},
      'invoice':{'total':r'(?:ödenecek\s+(?:toplam\s+)?tutar|genel\s+toplam|fatura\s+(?:toplamı|tutarı))\s*[:=]?\s*(?:TL\s*)?([\d.,]+)',
                 'invoice_number':r'(?:fatura\s*(?:numarası|no))\s*[:=]?\s*([A-Z0-9][A-Z0-9/-]{2,40})',
                 'issuer':r'(?:satıcı|firma|düzenleyen)\s*[:=]\s*([^\n]{2,100})',
                 'date':r'(?:fatura\s+tarihi)\s*[:=]?\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4})'},
      'statement':{'statement_total':r'(?:dönem\s+borcu|ekstre\s+borcu)\s*[:=]?\s*([\d.,]+)','minimum':r'(?:asgari\s+(?:ödeme|tutar))\s*[:=]?\s*([\d.,]+)','due':r'(?:son\s+ödeme\s+tarihi)\s*[:=]?\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4})'},
      'schedule':{'principal':r'(?:kredi\s+tutarı|anapara)\s*[:=]?\s*([\d.,]+)','total':r'(?:toplam\s+geri\s+ödeme)\s*[:=]?\s*([\d.,]+)'},
      'movements':{}
    }
    if typ=='invoice':
        extracted,warnings=_parse_invoice_text(text)
        result['fields'].update(extracted)
        result['warnings'].extend(warnings)
    else:
        for field,pattern in patterns[typ].items():
            m=re.search(pattern,text,flags=re.IGNORECASE)
            if m:
                try: result['fields'][field]=amount_cents(m.group(1)) if field in ('net','statement_total','minimum','principal','total') else m.group(1)
                except ValueError: result['warnings'].append(f'{field} okunamadı')
    if typ in ('statement','schedule','movements'):
        result['candidates'],row_warnings=preview_rows(text,typ)
        result['warnings'].extend(row_warnings)
    if typ=='payslip' and 'net' not in result['fields']:
        result['warnings'].append('Net ödenecek tutar belirlenemedi; elle kontrol edin')
    if typ in ('statement','movements'):
        result['warnings'].append('Otomatik finans kaydı yapılmaz; yalnız onayladığınız satırlar işlenir. Ödeme/iade/devir satırlarını alışveriş olarak eklemeyin')
    if typ=='schedule':
        result['warnings'].append('Ödeme planı inceleme kaydıdır; otomatik borç oluşturulmaz')
    return result

def stage(db, profile, path, typ, *, ocr=False, cancelled=None):
    path=Path(path)
    if path.is_symlink():
        raise ValueError('Bağlantı (symlink) üzerinden belge alınamaz')
    with path.open('rb') as handle:
        raw=handle.read(15*1024*1024+1)
    if len(raw)>15*1024*1024:raise ValueError('Belge 15 MB sınırını aşıyor')
    digest=hashlib.sha256(raw).hexdigest()
    if path.suffix.lower()=='.xml' and typ!='invoice':
        raise ValueError('XML belgeleri yalnızca fatura türünde alınabilir')
    parsed=parse_ubl_invoice(extract(path)) if path.suffix.lower()=='.xml' else parse(extract(path,ocr=ocr,cancelled=cancelled),typ)
    # The source could change between hashing and extraction (network shares,
    # another program, or a replaced file). Never store parsed data under a
    # digest belonging to different bytes.
    with path.open('rb') as handle:
        verified=handle.read(15*1024*1024+1)
    if len(verified)>15*1024*1024 or hashlib.sha256(verified).hexdigest()!=digest:
        raise ValueError('Belge okuma sırasında değişti; yeniden yükleyin')
    if cancelled is not None and cancelled():
        from src.documents.document_ocr import OCRCancelled
        raise OCRCancelled("Belge işlemi iptal edildi")
    with write_transaction(db):
        # The profile and write lock scope all identity checks; different bytes may
        # describe the same invoice (e.g. exported UBL with a different encoding).
        ettn=parsed.get('fields',{}).get('ettn') if typ=='invoice' else None
        if ettn:
            rows=db.execute('SELECT id,extracted_json FROM imported_documents WHERE profile_id=? AND doc_type=?',(profile,'invoice')).fetchall()
            for candidate_id, payload in rows:
                prior=json.loads(payload)
                if prior.get('fields',{}).get('ettn','').lower()!=ettn:continue
                keys=('total','invoice_number','date','issuer','currency')
                current=parsed['fields'];old=prior.get('fields',{})
                # Conflicting attributes are never silently deduplicated or posted.
                if any(current.get(k) and old.get(k) and str(current[k]).casefold()!=str(old[k]).casefold() for k in keys):
                    raise ValueError('ETTN çakışması: Aynı belge kimliğinde farklı fatura bilgileri bulundu; elle inceleyin')
                return candidate_id,False,prior
        existing=db.execute('SELECT id,extracted_json FROM imported_documents WHERE profile_id=? AND sha256=?',(profile,digest)).fetchone()
        if existing: return existing[0],False,json.loads(existing[1])
        cur=db.execute('INSERT INTO imported_documents(profile_id,sha256,filename,doc_type,extracted_json) VALUES(?,?,?,?,?)',(profile,digest,Path(path).name,typ,json.dumps(parsed,ensure_ascii=False)))
        return cur.lastrowid,True,parsed

def list_docs(db,profile):
    return db.execute('SELECT id,filename,doc_type,status,created_at,extracted_json FROM imported_documents WHERE profile_id=? ORDER BY id DESC',(profile,)).fetchall()

def approve_salary(db,profile,doc_id,account_id,net_cents,period,paid):
    return approve_document_entry(db,profile,doc_id,account_id=account_id,
        cents=net_cents,day=date.today().isoformat(),category='Maaş',
        description='Bordro',confirmed=paid,period=period)[0]


def approve_document_entry(db, profile, doc_id, *, account_id=None, card_id=None,
                           cents, day, category, description, confirmed,
                           source_line=None, period=''):
    """Post one reviewed entry or link an exact existing entry; no guessed totals.

    Statement purchases create card debt, never withdraw cash from a bank account.
    The write lock covers duplicate checks and posting across app processes.
    """
    if not confirmed:raise ValueError('Ödeme / alışveriş doğrulaması gerekli')
    if type(cents) is not int or not 0<cents<=10000000000:
        raise ValueError('Tutar geçersiz')
    if date.fromisoformat(day).isoformat()!=day:raise ValueError('Tarih YYYY-AA-GG biçiminde olmalı')
    if not category.strip() or not description.strip():raise ValueError('Kategori ve açıklama gerekli')
    if db.in_transaction:raise ValueError('Önce bekleyen işlemi tamamlayın')
    with db:
        db.execute('BEGIN IMMEDIATE')
        row=db.execute('SELECT doc_type,status,extracted_json FROM imported_documents WHERE id=? AND profile_id=?',(doc_id,profile)).fetchone()
        if not row or row[0] not in ('payslip','invoice','statement'):
            raise ValueError('Bordro, fatura veya kredi kartı ekstresi seçin')
        typ,status,payload=row
        parsed=json.loads(payload)
        if typ=='invoice':
            currency=str(parsed.get('fields',{}).get('currency','TRY')).upper()
            if currency not in ('TRY','TL','₺'):
                raise ValueError('Dövizli fatura TL finans kaydına aktarılamaz')
        key=str(source_line) if typ=='statement' else 'document'
        if status=='posted' or db.execute('SELECT 1 FROM document_posting_links WHERE document_id=? AND row_key=?',(doc_id,key)).fetchone():
            raise ValueError('Bu belge / satır zaten işlendi')
        purchase_id=tx_id=None;created=True
        if typ=='statement':
            candidate=next((x for x in parsed.get('candidates',[]) if x.get('source_line')==source_line),None)
            if not candidate or candidate['amount_cents']<=0:
                raise ValueError('Pozitif alışveriş satırı seçin; ödeme ve iadeler ayrı işlenmeli')
            if candidate['amount_cents']!=cents or candidate['date']!=day:
                raise ValueError('Onaylanan tutar ve tarih belge satırıyla eşleşmiyor')
            if re.search(r'ödeme|iade|devir|devreden|önceki\s+dönem',candidate['description'],re.I):
                raise ValueError('Ödeme, iade ve devreden borç alışveriş olarak aktarılamaz')
            if re.search(r'taksit|installment|\b\d+\s*/\s*\d+\b',candidate['description'],re.I):
                raise ValueError('Ekstre taksitini yeni alışveriş gibi eklemeyin; mevcut taksit planıyla karşılaştırın')
            card=db.execute('SELECT statement_day,due_day,credit_limit_cents FROM credit_cards WHERE id=? AND profile_id=?',(card_id,profile)).fetchone()
            if not card:raise ValueError('Kart bu profile ait değil')
            # A matching date+amount is ambiguous: link only if description also agrees.
            matches=db.execute('SELECT id,description FROM card_purchases WHERE card_id=? AND purchase_date=? AND total_cents=?',(card_id,day,cents)).fetchall()
            exact=[x[0] for x in matches if x[1].strip().casefold()==description.strip().casefold()]
            if matches and len(exact)!=1:raise ValueError('Aynı tarih/tutarda alışveriş var; önce mevcut kayıtla karşılaştırın')
            if exact:purchase_id=exact[0];created=False
            else:
                # Posting via document approval must enforce the same limit as manual purchases.
                outstanding=db.execute('''SELECT COALESCE(SUM(p.total_cents),0)
                    - COALESCE((SELECT SUM(pay.amount_cents) FROM card_payments pay WHERE pay.card_id=?),0)
                    FROM card_purchases p WHERE p.card_id=?''',(card_id,card_id)).fetchone()[0]
                if outstanding+cents>card[2]:
                    raise ValueError('Ekstre alışverişi kartın kullanılabilir limitini aşıyor')
                from src.banking.v04_core import first_due
                purchase_id=db.execute('INSERT INTO card_purchases(card_id,category,description,total_cents,installments,purchase_date) VALUES(?,?,?,?,1,?)',(card_id,category.strip(),description.strip(),cents,day)).lastrowid
                due=first_due(date.fromisoformat(day),card[0],card[1]).isoformat()
                db.execute('INSERT INTO card_installments(purchase_id,sequence,due_date,amount_cents) VALUES(?,1,?,?)',(purchase_id,due,cents))
        else:
            if not db.execute('SELECT 1 FROM accounts WHERE id=? AND profile_id=?',(account_id,profile)).fetchone():
                raise ValueError('Hesap bu profile ait değil')
            kind='income' if typ=='payslip' else 'expense'
            if typ=='payslip':
                if not period.strip():raise ValueError('Bordro dönemi gerekli')
                description='Bordro: '+period.strip()
            matches=db.execute('SELECT id,description FROM transactions WHERE account_id=? AND kind=? AND amount_cents=? AND substr(recorded_at,1,10)=?',(account_id,kind,cents,day)).fetchall()
            exact=[x[0] for x in matches if x[1].strip().casefold()==description.strip().casefold()]
            if matches and len(exact)!=1:raise ValueError('Aynı gün/tutarda işlem var; önce mevcut kayıtla karşılaştırın')
            if exact:tx_id=exact[0];created=False
            else:
                tx_id=db.execute('INSERT INTO transactions(profile_id,account_id,kind,category,description,amount_cents,recorded_at) VALUES(?,?,?,?,?,?,?)',(profile,account_id,kind,category.strip(),description.strip(),cents,day+' 12:00:00')).lastrowid
        db.execute('INSERT INTO document_posting_links(document_id,row_key,transaction_id,purchase_id) VALUES(?,?,?,?)',(doc_id,key,tx_id,purchase_id))
        if typ=='payslip':
            db.execute('INSERT OR IGNORE INTO document_income_links(document_id,transaction_id) VALUES(?,?)',(doc_id,tx_id))
        expected=len(parsed.get('candidates',[])) if typ=='statement' else 1
        count=db.execute('SELECT COUNT(*) FROM document_posting_links WHERE document_id=?',(doc_id,)).fetchone()[0]
        db.execute('UPDATE imported_documents SET status=? WHERE id=?',('posted' if count>=expected else 'partial',doc_id))
        return (purchase_id if typ=='statement' else tx_id),created
