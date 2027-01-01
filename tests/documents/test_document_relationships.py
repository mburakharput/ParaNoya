"""All data here are synthetic; the user database is never opened."""
import json
import tempfile
import unittest
from pathlib import Path
from src.core.finance_core import migrate, open_db, add_account
from src.documents.document_center import migrate_documents, stage
from src.documents.document_relationships import (migrate_document_relationships,correct_invoice,
    link_document,unlink_document,document_connections)
from src.finance.recurring_core import migrate_recurring,add_item
from src.finance.product_core import migrate_products,create_product
from tests.documents.test_invoice_ubl import sample_xml


class DocumentRelationshipTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        root=Path(self.temp.name);dbpath=root/'test.db'
        migrate(dbpath);self.db=open_db(dbpath);self.addCleanup(self.db.close)
        migrate_documents(self.db);migrate_document_relationships(self.db)
        migrate_products(self.db);migrate_recurring(self.db)
        add_account(self.db,1,'Örnek hesap','bank',200000)
        self.account=self.db.execute('SELECT id FROM accounts WHERE profile_id=1').fetchone()[0]
        self.xml=root/'fatura.xml';self.xml.write_text(sample_xml(total='1245.50'),encoding='utf-8')
        self.doc=stage(self.db,1,self.xml,'invoice')[0]
        with self.db:
            self.tx=self.db.execute('''INSERT INTO transactions(profile_id,account_id,kind,category,description,amount_cents,recorded_at)
              VALUES(1,?,'expense','Diğer','Örnek Ltd.',124550,'2026-11-19 12:00:00')''',(self.account,)).lastrowid
        self.before=self.db.execute('SELECT COUNT(*),SUM(amount_cents) FROM transactions').fetchone()

    def test_confirmed_existing_transaction_and_idempotency(self):
        self.assertTrue(link_document(self.db,1,self.doc,'transaction',self.tx,confirmed=True))
        self.assertFalse(link_document(self.db,1,self.doc,'transaction',self.tx,confirmed=True))
        self.assertEqual(self.db.execute('SELECT COUNT(*),SUM(amount_cents) FROM transactions').fetchone(),self.before)
        self.assertEqual(document_connections(self.db,1,self.doc)[0][1],self.tx)

    def test_no_confirmation_and_wrong_profile(self):
        with self.assertRaisesRegex(ValueError,'onay'):link_document(self.db,1,self.doc,'transaction',self.tx)
        with self.assertRaises(ValueError):link_document(self.db,2,self.doc,'transaction',self.tx,confirmed=True)
        with self.assertRaises(ValueError):correct_invoice(self.db,2,self.doc,issuer='A',invoice_number='X',day='2026-11-19',total_cents=124550)
        self.assertEqual(document_connections(self.db,1,self.doc),[])

    def test_wrong_amount_and_nonexpense(self):
        with self.db:
            self.db.execute('UPDATE transactions SET amount_cents=1 WHERE id=?',(self.tx,))
        with self.assertRaisesRegex(ValueError,'uyuşmuyor'):link_document(self.db,1,self.doc,'transaction',self.tx,confirmed=True)
        with self.db:self.db.execute("UPDATE transactions SET kind='income',amount_cents=124550 WHERE id=?",(self.tx,))
        with self.assertRaisesRegex(ValueError,'gider'):link_document(self.db,1,self.doc,'transaction',self.tx,confirmed=True)

    def test_correction_audit_and_immutable_ettn(self):
        original=json.loads(self.db.execute('SELECT extracted_json FROM imported_documents WHERE id=?',(self.doc,)).fetchone()[0])
        self.assertTrue(correct_invoice(self.db,1,self.doc,issuer='Yeni Satıcı',invoice_number='ABC123',day='2026-11-18',total_cents=124550))
        self.assertFalse(correct_invoice(self.db,1,self.doc,issuer='Yeni Satıcı',invoice_number='ABC123',day='2026-11-18',total_cents=124550))
        revised=json.loads(self.db.execute('SELECT extracted_json FROM imported_documents WHERE id=?',(self.doc,)).fetchone()[0])
        self.assertEqual(revised['fields']['ettn'],original['fields']['ettn'])
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM document_correction_audit').fetchone()[0],1)
        self.assertEqual(self.db.execute('SELECT COUNT(*),SUM(amount_cents) FROM transactions').fetchone(),self.before)

    def test_cannot_correct_after_connection_until_unlinked(self):
        link_document(self.db,1,self.doc,'transaction',self.tx,confirmed=True)
        with self.assertRaisesRegex(ValueError,'Bağlı'):correct_invoice(self.db,1,self.doc,issuer='A',invoice_number='B',day='2026-11-19',total_cents=124550)
        self.assertTrue(unlink_document(self.db,1,self.doc,'transaction',confirmed=True))
        self.assertTrue(correct_invoice(self.db,1,self.doc,issuer='A',invoice_number='B',day='2026-11-19',total_cents=124550))

    def test_product_and_subscription_links_are_nonfinancial(self):
        product=create_product(self.db,1,'Örnek cihaz','2026-11-19')
        subscription=add_item(self.db,1,'Örnek internet','subscription','İnternet',124550,'monthly','2026-11-19')
        link_document(self.db,1,self.doc,'product',product,confirmed=True)
        link_document(self.db,1,self.doc,'recurring',subscription,confirmed=True)
        self.assertEqual({r[0] for r in document_connections(self.db,1,self.doc)},{'product','recurring'})
        self.assertEqual(self.db.execute('SELECT COUNT(*),SUM(amount_cents) FROM transactions').fetchone(),self.before)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM recurring_payments').fetchone()[0],0)
        with self.assertRaises(ValueError):link_document(self.db,2,self.doc,'product',product,confirmed=True)

    def test_prevent_same_transaction_on_two_invoices(self):
        other=Path(self.temp.name)/'different.xml'
        other.write_text(sample_xml(total='1245.50').replace('12345678-1234-1234-1234-123456789abc','22345678-1234-1234-1234-123456789abc'),encoding='utf-8')
        second=stage(self.db,1,other,'invoice')[0]
        link_document(self.db,1,self.doc,'transaction',self.tx,confirmed=True)
        with self.assertRaisesRegex(ValueError,'başka bir belge'):link_document(self.db,1,second,'transaction',self.tx,confirmed=True)

if __name__=='__main__':unittest.main()
