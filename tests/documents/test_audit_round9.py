"""Regression coverage for invoice currency and safe archive replacement."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from src.documents.document_center import parse, stage, migrate_documents
from src.core.finance_core import migrate, open_db
from unittest.mock import patch
from src.documents.document_invoice_tools import export_document_archive

class AuditRound9Tests(unittest.TestCase):
    def test_foreign_total_inline_suffix(self):
        doc=parse('Genel Toplam: 30,00 USD','invoice')
        self.assertEqual(doc['fields']['currency'],'USD')
        self.assertNotIn('total',doc['fields'])
    def test_foreign_total_inline_prefix(self):
        doc=parse('Ödenecek Tutar: EUR 75,00','invoice')
        self.assertEqual(doc['fields']['currency'],'EUR')
        self.assertNotIn('total',doc['fields'])
    def test_conflicting_currency_needs_manual_review(self):
        doc=parse('Ödenecek Tutar: 50,00 EUR\nPara Birimi: TRY','invoice')
        self.assertNotIn('total',doc['fields'])
        self.assertTrue(any('çelişkili' in w for w in doc['warnings']))
    def test_try_suffix_is_cents(self):
        doc=parse('Genel Toplam: 1.234,56 TL','invoice')
        self.assertEqual(doc['fields']['total'],123456)
    def test_document_changed_during_extract_not_staged(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            migrate(root/'data.db')
            db=open_db(root/'data.db')
            try:
                migrate_documents(db)
                filename=root/'invoice.txt'
                filename.write_text('Genel Toplam: 50,00 TL')
                def changing_extract(path, **kwargs):
                    filename.write_text('Genel Toplam: 99,00 TL')
                    return 'Genel Toplam: 50,00 TL'
                with patch('src.documents.document_center.extract',side_effect=changing_extract):
                    with self.assertRaisesRegex(ValueError,'değişti'):
                        stage(db,1,filename,'invoice')
                self.assertEqual(db.execute('SELECT COUNT(*) FROM imported_documents').fetchone()[0],0)
            finally: db.close()
    def test_export_requires_overwrite_consent(self):
        with tempfile.TemporaryDirectory() as d:
            db=sqlite3.connect(':memory:')
            db.execute('CREATE TABLE imported_documents (id INTEGER,profile_id INTEGER,filename TEXT,doc_type TEXT,status TEXT,created_at TEXT,extracted_json TEXT)')
            path=Path(d)/'old.csv';path.write_text('DO NOT OVERWRITE')
            with self.assertRaises(FileExistsError):export_document_archive(db,1,path)
            self.assertEqual(path.read_text(),'DO NOT OVERWRITE')
            self.assertEqual(export_document_archive(db,1,path,overwrite=True),0)
            self.assertIn('Belge ID',path.read_text(encoding='utf-8-sig'))

if __name__=='__main__':unittest.main()
