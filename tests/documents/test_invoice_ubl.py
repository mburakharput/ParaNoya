"""Synthetic UBL-TR invoices only. Never uses personal documents."""
import tempfile
import unittest
from pathlib import Path
from src.core.finance_core import migrate, open_db, add_account, summary
from src.documents.document_center import parse, parse_ubl_invoice, stage, migrate_documents, amount_cents


def sample_xml(currency='TRY', total='1.245,50'):
    # UBL amount is normally dot-decimal; separately exercise both local formats.
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
 xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"
 xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2">
<cbc:ID>ABC2026000000001</cbc:ID><cbc:UUID>12345678-1234-1234-1234-123456789abc</cbc:UUID>
<cbc:IssueDate>2026-11-19</cbc:IssueDate>
<cac:AccountingSupplierParty><cac:Party><cac:PartyName><cbc:Name>Örnek Ltd.</cbc:Name></cac:PartyName></cac:Party></cac:AccountingSupplierParty>
<cac:LegalMonetaryTotal><cbc:PayableAmount currencyID="{currency}">{total}</cbc:PayableAmount></cac:LegalMonetaryTotal>
</Invoice>'''

class InvoiceUblTests(unittest.TestCase):
    def test_pdf_text_amount_is_cents(self):
        p=parse('Fatura No: ABC2026000000001\nGenel Toplam: 1.245,50 TL','invoice')
        self.assertEqual(p['fields']['total'],124550)
    def test_ubl_fields_and_total(self):
        p=parse_ubl_invoice(sample_xml(total='1245.50'))
        self.assertEqual(p['fields']['total'],124550)
        self.assertEqual(p['fields']['currency'],'TRY')
        self.assertEqual(p['fields']['issuer'],'Örnek Ltd.')
        self.assertEqual(p['fields']['ettn'],'12345678-1234-1234-1234-123456789abc')
    def test_foreign_currency_requires_review(self):
        p=parse_ubl_invoice(sample_xml(currency='EUR',total='15.00'))
        self.assertNotIn('total',p['fields'])
        self.assertTrue(any('TL dışındaki' in x for x in p['warnings']))
    def test_dtd_and_non_invoice_rejected(self):
        for raw in ('<!DOCTYPE Invoice [<!ENTITY x "evil">]><Invoice/>','<NotInvoice/>'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):parse_ubl_invoice(raw)
    def test_stage_duplicate_and_no_finance_posting(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);migrate(root/'finance.db');db=open_db(root/'finance.db')
            try:
                migrate_documents(db);add_account(db,1,'Örnek','bank',0)
                invoice=root/'invoice.xml';invoice.write_text(sample_xml(total='1245.50'),encoding='utf8')
                first=stage(db,1,invoice,'invoice')
                second=stage(db,1,invoice,'invoice')
                self.assertTrue(first[1]);self.assertFalse(second[1])
                self.assertEqual(first[0],second[0]);self.assertEqual(summary(db,1)[0:2],(0,0))
                with self.assertRaises(ValueError):stage(db,1,invoice,'payslip')
            finally:db.close()

if __name__=='__main__':unittest.main()
