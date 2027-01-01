"""Tests for document auto-tagger and saved-view filtering."""
from src.documents.auto_tagger import filter_documents_view, suggest_document_metadata


def test_suggest_document_metadata_detects_invoice_and_receipt():
    inv = suggest_document_metadata('e-Fatura Fatura No: ABC2027 Vergi Dairesi KDV Matrah')
    assert inv['doc_type'] == 'Fatura'
    assert 'fatura' in inv['tags']
    assert inv['confidence'] >= 0.6

    rec = suggest_document_metadata('Kasa Fişi Fiş No: 12 POS Satış Toplam KDV')
    assert rec['doc_type'] == 'Fiş'
    assert 'fiş' in rec['tags']

    dec = suggest_document_metadata('FAST Transfer Dekont Gönderen IBAN İşlem Referans')
    assert dec['doc_type'] == 'Dekont'


def test_filter_documents_view_supports_multiple_criteria():
    docs = [
        {'title': 'Laptop Fatura', 'doc_type': 'Fatura', 'tags': ['fatura', 'garanti'],
         'date': '2027-01-10', 'amount': '25000.00', 'matched_transaction_id': None},
        {'title': 'Market Fişi', 'doc_type': 'Fiş', 'tags': ['fiş', 'harcama'],
         'date': '2027-01-12', 'amount': '450.00', 'matched_transaction_id': 'tx-1'},
    ]
    matched = filter_documents_view(docs, {
        'doc_type': 'Fatura',
        'tags': ['garanti'],
        'min_amount': '1000',
        'unmatched_only': True,
    })
    assert len(matched) == 1
    assert matched[0]['title'] == 'Laptop Fatura'
