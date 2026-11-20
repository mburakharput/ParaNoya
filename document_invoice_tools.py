"""Invoice matches and exports are deliberately read-only (no ledger mutation)."""
import csv
import json
from datetime import date
from pathlib import Path


def invoice_matches(db, profile_id, document_id, *, max_results=20):
    '''Rank same-amount expenses; suggestions only, never book or auto-link.'''
    row=db.execute('SELECT doc_type,extracted_json FROM imported_documents WHERE id=? AND profile_id=?',
                   (document_id,profile_id)).fetchone()
    if not row or row[0]!='invoice':
        raise ValueError('Bu profilde fatura bulunamadı')
    fields=json.loads(row[1]).get('fields',{})
    cents=fields.get('total')
    currency=str(fields.get('currency','TRY')).upper()
    if currency not in ('TRY','TL','₺'):
        return {'matches':[], 'warning':'Dövizli faturalar TL giderleriyle eşleştirilemez'}
    if type(cents) is not int or cents<=0:
        return {'matches':[], 'warning':'Fatura tutarı doğrulanmadı; eşleştirme yapılamaz'}
    raw_date=str(fields.get('date','')).strip()
    try:
        if len(raw_date)==10 and raw_date[4]=='-':day=date.fromisoformat(raw_date)
        else:
            from datetime import datetime
            day=datetime.strptime(raw_date.replace('/','.'),'%d.%m.%Y').date()
    except ValueError:day=None
    # Restrict to same profile and amount, and cap scanning of old entries.
    rows=db.execute('''SELECT t.id,t.account_id,t.recorded_at,t.description,t.category
        FROM transactions t WHERE t.profile_id=? AND t.kind='expense' AND t.amount_cents=?
        ORDER BY t.id DESC LIMIT 500''',(profile_id,cents)).fetchall()
    issuer=str(fields.get('issuer','')).strip().casefold()
    result=[]
    for txid,account,when,description,category in rows:
        try:distance=abs((date.fromisoformat(when[:10])-day).days) if day else None
        except (ValueError,TypeError):distance=None
        same_day=distance==0
        issuer_seen=bool(issuer and issuer in (description or '').casefold())
        near_day=distance is not None and distance<=3
        # Confidence is deliberately non-authoritative; always require approval.
        strength='güçlü aday' if same_day and issuer_seen else 'inceleme gerekli'
        score=(3 if same_day else 2 if near_day else 0)+(2 if issuer_seen else 0)
        result.append({'transaction_id':txid,'account_id':account,'date':when[:10],
                       'description':description,'category':category,'same_day':same_day,
                       'date_distance_days':distance,'issuer_in_description':issuer_seen,
                       'confidence':strength,'_score':score})
    result.sort(key=lambda row:(-row['_score'],row['date_distance_days'] if row['date_distance_days'] is not None else 999999,-row['transaction_id']))
    limit=min(max(1,int(max_results)),100)
    matches=result[:limit]
    for row in matches:row.pop('_score',None)
    return {'matches':matches,'warning':'Adaylar yalnız öneridir; eşleşme için kullanıcı doğrulaması gerekir'}


def export_document_archive(db, profile_id, output_path, *, overwrite=False):
    """Export metadata only; never export full extracted text or private attachments."""
    path=Path(output_path)
    if path.suffix.lower()!='.csv':raise ValueError('Yalnız CSV dosyası oluşturulabilir')
    if path.is_symlink():raise ValueError('Bağlantı hedefi üzerine belge dışa aktarılamaz')
    if path.exists() and not overwrite:raise FileExistsError('CSV dosyası zaten var; değiştirmek için açık onay gerekir')
    rows=db.execute("""SELECT id,filename,doc_type,status,created_at,extracted_json
                       FROM imported_documents WHERE profile_id=? ORDER BY id""",(profile_id,)).fetchall()
    def protect(value):
        value=str(value or '')
        # Excel and other spreadsheet applications may evaluate cells as formulas.
        return "'"+value if value.lstrip().startswith(('=','+','-','@','\t','\r')) else value
    # Use a temporary file and atomic replace: no incomplete final CSV on failure.
    import os, tempfile
    fd,tmp=tempfile.mkstemp(prefix='.paranoya-export-',suffix='.tmp',dir=str(path.parent))
    try:
        with os.fdopen(fd,'w',newline='',encoding='utf-8-sig') as handle:
            writer=csv.writer(handle)
            writer.writerow(['Belge ID','Dosya','Tür','Durum','Eklenme','ETTN','Fatura No','Satıcı','Tarih','Tutar (TL)','Para Birimi'])
            for did,name,typ,status,created,payload in rows:
                fields=json.loads(payload).get('fields',{})
                cents=fields.get('total') if typ=='invoice' else fields.get('net')
                amount=f'{cents/100:.2f}' if type(cents) is int else ''
                writer.writerow([protect(v) for v in (did,name,typ,status,created,fields.get('ettn',''),
                    fields.get('invoice_number',''),fields.get('issuer',''),fields.get('date',''),amount,fields.get('currency',''))])
            handle.flush();os.fsync(handle.fileno())
        # Refuse an unexpected destination appearing after the export began.
        # The GUI explicitly passes overwrite=True only after user consent.
        if path.is_symlink():raise ValueError('Bağlantı hedefi üzerine belge dışa aktarılamaz')
        if path.exists() and not overwrite:raise FileExistsError('CSV dosyası zaten var')
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return len(rows)


def invoice_related_suggestions(db, profile_id, document_id, *, max_results=10):
    """Suggest existing products/recurring plans for review; never link or pay them.

    Exact amounts are a filter only for recurring items; seller or product seller
    text should also match. Uncertain entries are not promoted as confirmed.
    """
    row=db.execute('SELECT doc_type,extracted_json FROM imported_documents WHERE id=? AND profile_id=?',
                   (document_id,profile_id)).fetchone()
    if not row or row[0]!='invoice':raise ValueError('Bu profilde fatura bulunamadı')
    fields=json.loads(row[1]).get('fields',{})
    issuer=str(fields.get('issuer','')).strip().casefold()
    total=fields.get('total')
    if len(issuer)<3 or type(total) is not int or total<=0:
        return {'products':[],'recurring':[],'warning':'Satıcı veya tutar eksik; bağlantıyı elle kontrol edin'}
    products=[]
    for ident,name,seller,price,day in db.execute('SELECT id,name,seller,price_cents,purchase_date FROM products WHERE profile_id=? ORDER BY id DESC LIMIT 500',(profile_id,)):
        if not seller or len(seller.strip())<3 or not (issuer in seller.casefold() or seller.casefold() in issuer):continue
        if price not in (0,total):continue
        products.append({'id':ident,'name':name,'seller':seller,'amount_cents':price,'date':day})
    recurring=[]
    for ident,name,amount,kind in db.execute('SELECT id,name,amount_cents,kind FROM recurring_items WHERE profile_id=? AND active=1 ORDER BY id DESC LIMIT 500',(profile_id,)):
        if amount!=total:continue
        if len(name.strip())<3 or (name.casefold() not in issuer and issuer not in name.casefold()):continue
        recurring.append({'id':ident,'name':name,'amount_cents':amount,'kind':kind})
    limit=min(max(1,int(max_results)),100)
    return {'products':products[:limit],'recurring':recurring[:limit],
            'warning':'Yalnızca olası ilişkiler listelenir; hiçbir belge otomatik bağlanmaz'}


def document_connection_counts(db, profile_id):
    """Profile-scoped, read-only connection counts for archive rendering."""
    rows=db.execute('SELECT c.document_id,COUNT(*) FROM document_connections c JOIN imported_documents d ON d.id=c.document_id WHERE d.profile_id=? GROUP BY c.document_id',(profile_id,)).fetchall()
    return dict(rows)
