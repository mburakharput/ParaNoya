"""Explicit, profile-scoped document corrections and connections.

No operation in this module creates, changes or deletes a financial transaction,
recurring payment or product. Everything requires an explicit caller action.
"""
import json
from datetime import date
from decimal import Decimal
from src.storage.write_transaction import write_transaction
from src.documents.document_center import amount_cents


def migrate_document_relationships(db):
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS document_connections (
            document_id INTEGER NOT NULL REFERENCES imported_documents(id),
            target_kind TEXT NOT NULL CHECK(target_kind IN ('transaction','product','recurring')),
            target_id INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(document_id,target_kind),
            UNIQUE(target_kind,target_id,document_id))''')
        db.execute('''CREATE TABLE IF NOT EXISTS document_correction_audit (
            id INTEGER PRIMARY KEY,
            document_id INTEGER NOT NULL REFERENCES imported_documents(id),
            old_fields TEXT NOT NULL,
            new_fields TEXT NOT NULL,
            changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')


def _invoice(db, profile, document_id):
    row=db.execute('''SELECT doc_type,status,extracted_json FROM imported_documents
        WHERE id=? AND profile_id=?''',(document_id,profile)).fetchone()
    if not row or row[0]!='invoice':raise ValueError('Bu profile ait fatura bulunamadı')
    return row


def correct_invoice(db,profile,document_id,*,issuer,invoice_number,day,total_cents):
    """Amend review fields, not immutable PDF or ETTN; preserve before/after audit."""
    if type(total_cents) is not int or not 0<total_cents<=10000000000:
        raise ValueError('Fatura tutarı geçersiz')
    day=date.fromisoformat(day).isoformat()
    if not issuer.strip() or not invoice_number.strip():
        raise ValueError('Satıcı ve fatura numarası gerekli')
    if max(len(issuer),len(invoice_number))>150:
        raise ValueError('Fatura alanı çok uzun')
    with write_transaction(db):
        typ,status,payload=_invoice(db,profile,document_id)
        if status!='pending':raise ValueError('İşlenmiş faturanın bilgileri değiştirilemez')
        if db.execute('SELECT 1 FROM document_connections WHERE document_id=?',(document_id,)).fetchone():
            raise ValueError('Bağlı faturanın bilgileri değiştirilemez; önce bağlantıyı kaldırın')
        parsed=json.loads(payload);old=dict(parsed.get('fields',{}))
        updated=dict(old,issuer=issuer.strip(),invoice_number=invoice_number.strip(),date=day,total=total_cents)
        if updated==old:return False
        # Explicit corrections do not change a document's ETTN or its file hash.
        parsed['fields']=updated
        parsed.setdefault('warnings',[])
        if 'Kullanıcı tarafından düzeltilmiş alanlar var; özgün belgeyi kontrol edin' not in parsed['warnings']:
            parsed['warnings'].append('Kullanıcı tarafından düzeltilmiş alanlar var; özgün belgeyi kontrol edin')
        db.execute('UPDATE imported_documents SET extracted_json=? WHERE id=? AND profile_id=?',
                   (json.dumps(parsed,ensure_ascii=False),document_id,profile))
        db.execute('INSERT INTO document_correction_audit(document_id,old_fields,new_fields) VALUES(?,?,?)',
                   (document_id,json.dumps(old,ensure_ascii=False),json.dumps(updated,ensure_ascii=False)))
        return True


def link_document(db,profile,document_id,target_kind,target_id,*,confirmed=False):
    """A user-confirmed existing-record association; never posts a second expense."""
    if not confirmed:raise ValueError('Bağlantı için kullanıcı onayı gerekli')
    if target_kind not in ('transaction','product','recurring'):
        raise ValueError('Desteklenmeyen bağlantı türü')
    with write_transaction(db):
        _,_,payload=_invoice(db,profile,document_id)
        fields=json.loads(payload).get('fields',{})
        if target_kind=='transaction':
            currency=str(fields.get('currency','TRY')).upper()
            if currency not in ('TRY','TL','₺'):
                raise ValueError('Dövizli fatura TL gider kaydına bağlanamaz')
            row=db.execute('''SELECT kind,amount_cents FROM transactions WHERE id=? AND profile_id=?''',
                           (target_id,profile)).fetchone()
            if not row or row[0]!='expense':raise ValueError('Bu profile ait gider bulunamadı')
            if type(fields.get('total')) is not int or row[1]!=fields['total']:
                raise ValueError('Belge tutarıyla gider tutarı uyuşmuyor')
            existing=db.execute('''SELECT document_id FROM document_connections
                WHERE target_kind='transaction' AND target_id=?''',(target_id,)).fetchone()
            if existing and existing[0]!=document_id:
                raise ValueError('Bu gider başka bir belgeyle ilişkilendirilmiş')
            linked=db.execute('''SELECT document_id FROM document_posting_links
                WHERE transaction_id=?''',(target_id,)).fetchone()
            if linked and linked[0]!=document_id:
                raise ValueError('Bu gider başka bir belgeden oluşturulmuş')
        elif target_kind=='product':
            row=db.execute('SELECT id FROM products WHERE id=? AND profile_id=?',(target_id,profile)).fetchone()
            if not row:raise ValueError('Bu profile ait ürün bulunamadı')
        else:
            row=db.execute('SELECT id FROM recurring_items WHERE id=? AND profile_id=?',(target_id,profile)).fetchone()
            if not row:raise ValueError('Bu profile ait düzenli ödeme bulunamadı')
        previous=db.execute('''SELECT target_id FROM document_connections
            WHERE document_id=? AND target_kind=?''',(document_id,target_kind)).fetchone()
        if previous:
            if previous[0]==target_id:return False
            raise ValueError('Önce mevcut bağlantıyı kaldırın')
        db.execute('INSERT INTO document_connections(document_id,target_kind,target_id) VALUES(?,?,?)',
                   (document_id,target_kind,target_id))
        return True


def unlink_document(db,profile,document_id,target_kind,*,confirmed=False):
    if not confirmed:raise ValueError('Bağlantıyı kaldırmak için onay gerekli')
    with write_transaction(db):
        _invoice(db,profile,document_id)
        return db.execute('''DELETE FROM document_connections WHERE document_id=? AND target_kind=?''',
                          (document_id,target_kind)).rowcount>0


def document_connections(db,profile,document_id):
    _invoice(db,profile,document_id)
    return db.execute('SELECT target_kind,target_id,created_at FROM document_connections WHERE document_id=? ORDER BY target_kind',
                      (document_id,)).fetchall()
