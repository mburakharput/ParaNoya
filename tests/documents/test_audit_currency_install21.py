"""Regression tests for a real currency safety gap and Windows icon packaging."""
import json
import tempfile
import unittest
from pathlib import Path
from src.core.finance_core import migrate, open_db, add_account
from src.documents.document_center import migrate_documents, stage, approve_document_entry
from src.documents.document_relationships import migrate_document_relationships, link_document, correct_invoice
from src.documents.document_invoice_tools import invoice_matches


class CurrencyAndBundleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        folder = Path(self.tmp.name)
        dbpath = folder / 'synthetic.db'
        migrate(dbpath)
        self.db = open_db(dbpath)
        self.addCleanup(self.db.close)
        migrate_documents(self.db)
        migrate_document_relationships(self.db)
        add_account(self.db, 1, 'Örnek banka', 'bank', 100000)
        self.account = self.db.execute('SELECT id FROM accounts WHERE profile_id=1').fetchone()[0]
        self.f = folder / 'foreign.txt'
        self.f.write_text('Satıcı: Örnek Ltd.\nFatura No: F20260001\nGenel Toplam: 25,00 USD',encoding='utf-8')
        self.doc = stage(self.db,1,self.f,'invoice')[0]
        self.tx = self.db.execute("INSERT INTO transactions(profile_id,account_id,kind,category,description,amount_cents,recorded_at) VALUES(1,?,'expense','Fatura','Örnek Ltd.',2500,'2026-11-20')",(self.account,)).lastrowid
        self.db.commit()

    def test_foreign_invoice_cannot_be_posted_even_with_manual_cents(self):
        before = self.db.execute('SELECT COUNT(*) FROM transactions').fetchone()[0]
        with self.assertRaisesRegex(ValueError,'Dövizli'):
            approve_document_entry(self.db,1,self.doc,account_id=self.account,cents=2500,day='2026-11-20',category='Fatura',description='Örnek Ltd.',confirmed=True)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM transactions').fetchone()[0],before)

    def test_foreign_invoice_cannot_link_even_after_manual_amount_edit(self):
        correct_invoice(self.db,1,self.doc,issuer='Örnek Ltd.',invoice_number='F20260001',day='2026-11-20',total_cents=2500)
        with self.assertRaisesRegex(ValueError,'Dövizli'):
            link_document(self.db,1,self.doc,'transaction',self.tx,confirmed=True)
        self.assertEqual(invoice_matches(self.db,1,self.doc)['matches'],[])
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM document_connections').fetchone()[0],0)

    def test_chevron_svg_is_in_installer_bundle(self):
        root=Path(__file__).resolve().parents[2]
        self.assertTrue((root/'assets'/'chevron-up.svg').is_file())
        spec=(root/'ParaNoya.spec').read_text(encoding='utf-8')
        self.assertIn("(str(root / 'assets' / 'chevron-up.svg'), 'assets')",spec)

if __name__ == '__main__': unittest.main()
