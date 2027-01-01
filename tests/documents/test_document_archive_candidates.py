"""Synthetic database checks for non-mutating archive suggestions and counts."""
import tempfile
import unittest
from pathlib import Path
from src.core.finance_core import migrate, open_db, add_account
from src.documents.document_center import migrate_documents, stage
from src.documents.document_relationships import migrate_document_relationships, link_document
from src.documents.document_invoice_tools import invoice_related_suggestions, document_connection_counts
from src.finance.recurring_core import migrate_recurring, add_item
from src.finance.product_core import migrate_products, create_product
from tests.documents.test_invoice_ubl import sample_xml


class ArchiveCandidateTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        root=Path(tmp.name);path=root/'test.db'
        migrate(path);self.db=open_db(path);self.addCleanup(self.db.close)
        migrate_documents(self.db);migrate_document_relationships(self.db)
        migrate_products(self.db);migrate_recurring(self.db)
        self.xml=root/'sample.xml'
        self.xml.write_text(sample_xml(total='1245.50'),encoding='utf-8')
        self.doc=stage(self.db,1,self.xml,'invoice')[0]
        self.fields=__import__('json').loads(self.db.execute('SELECT extracted_json FROM imported_documents WHERE id=?',(self.doc,)).fetchone()[0])['fields']
        self.issuer=self.fields['issuer']
        self.before=self.db.total_changes

    def test_product_recommendation_does_not_create_records(self):
        product=create_product(self.db,1,'Cihaz','2026-11-19',price_cents=124550,seller=self.issuer)
        other=create_product(self.db,1,'Farklı','2026-11-19',price_cents=200,seller=self.issuer)
        before=self.db.total_changes
        results=invoice_related_suggestions(self.db,1,self.doc)
        self.assertEqual([r['id'] for r in results['products']],[product])
        self.assertNotIn(other,[r['id'] for r in results['products']])
        self.assertEqual(self.db.total_changes,before)

    def test_recurring_exact_amount_and_name(self):
        good=add_item(self.db,1,self.issuer,'bill','Fatura',124550,'monthly','2026-11-19')
        add_item(self.db,1,self.issuer,'bill','Fatura',200,'monthly','2026-11-19')
        before=self.db.total_changes
        result=invoice_related_suggestions(self.db,1,self.doc)
        self.assertEqual([r['id'] for r in result['recurring']],[good])
        self.assertEqual(self.db.total_changes,before)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM recurring_payments').fetchone()[0],0)

    def test_profile_isolation_and_missing_invoice(self):
        create_product(self.db,2,'Gizli','2026-11-19',price_cents=124550,seller=self.issuer)
        add_item(self.db,2,self.issuer,'bill','Fatura',124550,'monthly','2026-11-19')
        self.assertEqual(invoice_related_suggestions(self.db,1,self.doc)['products'],[])
        self.assertEqual(invoice_related_suggestions(self.db,1,self.doc)['recurring'],[])
        with self.assertRaises(ValueError):invoice_related_suggestions(self.db,2,self.doc)

    def test_connection_count_is_profile_scoped(self):
        item=create_product(self.db,1,'Cihaz','2026-11-19')
        link_document(self.db,1,self.doc,'product',item,confirmed=True)
        self.assertEqual(document_connection_counts(self.db,1),{self.doc:1})
        self.assertEqual(document_connection_counts(self.db,2),{})

    def test_missing_fields_yield_no_suggestions(self):
        import json
        row=self.db.execute('SELECT extracted_json FROM imported_documents WHERE id=?',(self.doc,)).fetchone()
        payload=json.loads(row[0]);payload['fields'].pop('total',None)
        with self.db:self.db.execute('UPDATE imported_documents SET extracted_json=? WHERE id=?',(json.dumps(payload),self.doc))
        self.assertEqual(invoice_related_suggestions(self.db,1,self.doc)['products'],[])

if __name__=='__main__':unittest.main()
