"""New invoice archive features tested only with synthetic isolated SQLite databases."""
import csv
import tempfile
import unittest
from pathlib import Path

from src.core.finance_core import migrate, open_db, add_account
from src.documents.document_center import migrate_documents, parse_ubl_invoice, stage
from src.documents.document_invoice_tools import invoice_matches, export_document_archive
from tests.documents.test_invoice_ubl import sample_xml


class InvoiceArchiveExtensionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)
        dbfile=self.folder/'synthetic.db'
        migrate(dbfile)
        self.db=open_db(dbfile)
        self.addCleanup(self.db.close)
        migrate_documents(self.db)
        add_account(self.db,1,'Test Hesabı','bank',0)
        self.account=self.db.execute('SELECT id FROM accounts WHERE profile_id=1 AND name=?',('Test Hesabı',)).fetchone()[0]

    def save(self,name,content):
        path=self.folder/name
        path.write_text(content,encoding='utf-8')
        return path

    def test_ettn_same_invoice_different_bytes_deduplicated(self):
        first=stage(self.db,1,self.save('a.xml',sample_xml(total='1245.50')),'invoice')
        second=stage(self.db,1,self.save('b.xml',sample_xml(total='1245.50').replace('Örnek Ltd.','Örnek Ltd. ')),'invoice')
        self.assertTrue(first[1]);self.assertFalse(second[1])
        self.assertEqual(first[0],second[0])
        count=self.db.execute('SELECT COUNT(*) FROM imported_documents').fetchone()[0]
        self.assertEqual(count,1)

    def test_ettn_conflicting_total_rejected(self):
        stage(self.db,1,self.save('a.xml',sample_xml(total='1245.50')),'invoice')
        with self.assertRaisesRegex(ValueError,'ETTN çakışması'):
            stage(self.db,1,self.save('b.xml',sample_xml(total='999.00')),'invoice')
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM imported_documents').fetchone()[0],1)

    def test_ettn_is_scoped_by_profile(self):
        invoice=self.save('a.xml',sample_xml(total='1245.50'))
        a=stage(self.db,1,invoice,'invoice')
        b=stage(self.db,2,invoice,'invoice')
        self.assertTrue(a[1]);self.assertTrue(b[1]);self.assertNotEqual(a[0],b[0])

    def test_invoice_matches_are_read_only_and_profile_scoped(self):
        doc=stage(self.db,1,self.save('a.xml',sample_xml(total='1245.50')),'invoice')[0]
        with self.db:
            self.db.execute('''INSERT INTO transactions(profile_id,account_id,kind,category,description,amount_cents,recorded_at)
                VALUES(1,?, 'expense','Fatura','Örnek Ltd. elektrik',124550,'2026-11-19 12:00:00')''',(self.account,))
        results=invoice_matches(self.db,1,doc)
        self.assertEqual(len(results['matches']),1)
        self.assertEqual(results['matches'][0]['confidence'],'güçlü aday')
        with self.assertRaises(ValueError):invoice_matches(self.db,2,doc)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM document_posting_links').fetchone()[0],0)

    def test_csv_formula_escape_and_no_raw_text(self):
        stage(self.db,1,self.save('=danger.xml',sample_xml(total='1245.50')),'invoice')
        out=self.folder/'archive.csv'
        self.assertEqual(export_document_archive(self.db,1,out),1)
        with out.open(encoding='utf-8-sig',newline='') as handle:
            rows=list(csv.reader(handle))
        self.assertTrue(rows[1][1].startswith("'="))
        self.assertEqual(rows[1][9],'1245.50')
        self.assertNotIn('sample',','.join(rows[0]).lower())
        self.assertEqual(len(rows),2)

    def test_invalid_ubl_date_and_uuid_trigger_warnings(self):
        content=sample_xml().replace('2026-11-19','2026-99-99').replace('12345678-1234-1234-1234-123456789abc','not-a-uuid')
        parsed=parse_ubl_invoice(content)
        self.assertNotIn('date',parsed['fields'])
        self.assertNotIn('ettn',parsed['fields'])
        self.assertTrue(any('geçersiz' in s for s in parsed['warnings']))

if __name__=='__main__':unittest.main()
