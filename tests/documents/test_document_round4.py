"""Round-4 synthetic invoice extraction and ledger read-only matching tests."""
import tempfile
import unittest
from pathlib import Path
from src.documents.document_center import parse, migrate_documents, stage
from src.documents.document_invoice_tools import invoice_matches
from src.core.finance_core import migrate, open_db, add_account
from tests.documents.test_invoice_ubl import sample_xml


class InvoiceTextTests(unittest.TestCase):
    def test_turkish_invoice_variations(self):
        invoice=parse('''Satıcı: Örnek Teknoloji Ltd.\nBelge No: ABC2026000000001\nDüzenleme Tarihi: 19/11/2026\nETTN: 12345678-1234-1234-1234-123456789ABC\nVergiler Dahil Toplam Tutar: 1 245,50 TL''','invoice')
        self.assertEqual(invoice['fields']['total'],124550)
        self.assertEqual(invoice['fields']['date'],'2026-11-19')
        self.assertEqual(invoice['fields']['issuer'],'Örnek Teknoloji Ltd.')
        self.assertEqual(invoice['fields']['invoice_number'],'ABC2026000000001')
        self.assertEqual(invoice['fields']['ettn'],'12345678-1234-1234-1234-123456789abc')

    def test_invalid_date_stays_unverified(self):
        invoice=parse('Fatura Tarihi: 31.02.2026\nGenel Toplam: 350,00 TL','invoice')
        self.assertNotIn('date',invoice['fields'])
        self.assertTrue(any('geçersiz' in x for x in invoice['warnings']))

    def test_foreign_currency_never_suggests_try_total(self):
        invoice=parse('Genel Toplam: 25,00\nPara Birimi: EUR','invoice')
        self.assertNotIn('total',invoice['fields'])
        self.assertEqual(invoice['fields']['currency'],'EUR')

    def test_no_total_does_not_invent_amount(self):
        invoice=parse('Fatura No: XYZ12345\nAçıklama: danışmanlık hizmeti','invoice')
        self.assertNotIn('total',invoice['fields'])


class RankedMatchingTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        root=Path(temp.name)
        migrate(root/'test.db');self.db=open_db(root/'test.db');self.addCleanup(self.db.close)
        migrate_documents(self.db)
        add_account(self.db,1,'Örnek banka','bank',0)
        self.account=self.db.execute('SELECT id FROM accounts WHERE profile_id=1').fetchone()[0]
        xml=root/'sample.xml';xml.write_text(sample_xml(total='1245.50'),encoding='utf-8')
        self.doc=stage(self.db,1,xml,'invoice')[0]

    def add_expense(self, day, description, amount=124550, profile=1):
        with self.db:
            return self.db.execute("INSERT INTO transactions(profile_id,account_id,kind,category,description,amount_cents,recorded_at) VALUES(?,?,'expense','Diğer',?,?,?)",
                (profile,self.account,description,amount,day+' 12:00:00')).lastrowid

    def test_relevance_order_and_never_write(self):
        wrong=self.add_expense('2026-11-19','Başka alışveriş')
        near=self.add_expense('2026-11-20','Örnek Ltd.')
        exact=self.add_expense('2026-11-19','Örnek Ltd.')
        self.add_expense('2026-11-19','Örnek Ltd.',amount=50000)
        before=self.db.execute('SELECT COUNT(*) FROM transactions').fetchone()[0]
        matches=invoice_matches(self.db,1,self.doc)['matches']
        self.assertEqual([r['transaction_id'] for r in matches[:3]],[exact,near,wrong])
        self.assertEqual(matches[0]['confidence'],'güçlü aday')
        self.assertEqual(matches[1]['confidence'],'inceleme gerekli')
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM transactions').fetchone()[0],before)

    def test_no_cross_profile_leaks(self):
        self.add_expense('2026-11-19','Örnek Ltd.')
        self.assertRaises(ValueError,invoice_matches,self.db,2,self.doc)

    def test_result_limit(self):
        for i in range(4):self.add_expense('2026-11-19',f'Örnek {i}')
        self.assertEqual(len(invoice_matches(self.db,1,self.doc,max_results=2)['matches']),2)

if __name__=='__main__': unittest.main()
