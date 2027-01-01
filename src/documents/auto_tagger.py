"""Rule-based document auto-tagging & saved views (inspired by Paperless-ngx)."""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Any

DEFAULT_DOCUMENT_RULES: list[dict[str, Any]] = [
    {
        'name': 'e-Fatura / Fatura',
        'doc_type': 'Fatura',
        'tags': ['fatura'],
        'keywords': ('e-fatura', 'e-arşiv', 'fatura no', 'vergi dairesi', 'kdv', 'matrah', 'invoice'),
    },
    {
        'name': 'Market / Alışveriş Fişi',
        'doc_type': 'Fiş',
        'tags': ['fiş', 'harcama'],
        'keywords': ('fiş no', 'kasa fişi', 'toplam kdv', 'pos satış', 'ekü', 'z no'),
    },
    {
        'name': 'Banka Dekontu / Transfer',
        'doc_type': 'Dekont',
        'tags': ['banka', 'dekont'],
        'keywords': ('dekont', 'havale', 'eft', 'fast transfer', 'işlem referans', 'gönderen iban'),
    },
    {
        'name': 'Kredi Kartı / Hesap Ekstresi',
        'doc_type': 'Ekstre',
        'tags': ['banka', 'ekstre'],
        'keywords': ('hesap özeti', 'son ödeme tarihi', 'asgari ödeme', 'dönem borcu', 'ekstre'),
    },
    {
        'name': 'Garanti Belgesi',
        'doc_type': 'Garanti',
        'tags': ['garanti'],
        'keywords': ('garanti belgesi', 'garanti süresi', 'seri no', 'yetkili servis'),
    },
    {
        'name': 'Sözleşme / Poliçe',
        'doc_type': 'Sözleşme',
        'tags': ['sözleşme'],
        'keywords': ('sözleşme', 'poliçe', 'sigorta', 'kasko', 'dask', 'kira sözleşmesi'),
    },
]


def suggest_document_metadata(
    text: str,
    *,
    filename: str = '',
    custom_rules: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Suggest document type and tags from OCR/UBL text and filename."""
    haystack = f'{filename}\n{text}'.casefold()
    rules = list(custom_rules or ()) + DEFAULT_DOCUMENT_RULES
    best_type = 'Diğer'
    best_hits = 0
    tags: list[str] = []
    matched_rules: list[str] = []

    for rule in rules:
        keywords = rule.get('keywords') or ()
        hits = sum(1 for kw in keywords if str(kw).casefold() in haystack)
        pattern = rule.get('regex')
        if pattern and re.search(str(pattern), haystack, re.IGNORECASE):
            hits += 2
        if hits > 0:
            matched_rules.append(str(rule.get('name') or rule.get('doc_type') or 'kural'))
            for tag in rule.get('tags') or ():
                if tag not in tags:
                    tags.append(str(tag))
            if hits > best_hits and rule.get('doc_type'):
                best_hits = hits
                best_type = str(rule['doc_type'])

    return {
        'doc_type': best_type,
        'tags': tags,
        'matched_rules': matched_rules,
        'confidence': min(1.0, round(best_hits / 3.0, 2)),
    }


def _dec(value: Any) -> Decimal | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return Decimal(str(value).strip().replace(',', '.'))
    except (InvalidOperation, ValueError):
        return None


def filter_documents_view(documents: list[dict[str, Any]], view: dict[str, Any]) -> list[dict[str, Any]]:
    """Filter document records using a saved-view specification dictionary."""
    query = str(view.get('query') or '').strip().casefold()
    doc_type = str(view.get('doc_type') or '').strip().casefold()
    required_tags = {str(t).strip().casefold() for t in (view.get('tags') or ()) if str(t).strip()}
    min_amount = _dec(view.get('min_amount'))
    max_amount = _dec(view.get('max_amount'))
    date_from = str(view.get('date_from') or '').strip()[:10]
    date_to = str(view.get('date_to') or '').strip()[:10]
    unmatched_only = bool(view.get('unmatched_only', False))

    result: list[dict[str, Any]] = []
    for doc in documents:
        if doc_type and str(doc.get('doc_type') or '').strip().casefold() != doc_type:
            continue
        if required_tags:
            doc_tags = {str(t).strip().casefold() for t in (doc.get('tags') or ())}
            if not required_tags.issubset(doc_tags):
                continue
        if unmatched_only and doc.get('matched_transaction_id'):
            continue
        doc_date = str(doc.get('date') or '').strip()[:10]
        if date_from and (not doc_date or doc_date < date_from):
            continue
        if date_to and (not doc_date or doc_date > date_to):
            continue
        amount = _dec(doc.get('amount'))
        if min_amount is not None and (amount is None or amount < min_amount):
            continue
        if max_amount is not None and (amount is None or amount > max_amount):
            continue
        if query:
            blob = ' '.join(str(doc.get(k) or '') for k in ('title', 'filename', 'vendor', 'note', 'text')).casefold()
            if query not in blob:
                continue
        result.append(doc)
    return result
