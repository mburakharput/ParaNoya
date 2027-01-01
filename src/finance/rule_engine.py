"""Declarative transaction classification rule engine & duplicate detector.

Inspired by Actual Budget and Firefly III. Pure Python, zero side effects,
Decimal-safe amount comparisons, and bounded regex validation.
"""
from __future__ import annotations

import hashlib
import re
from decimal import Decimal, InvalidOperation
from typing import Any

ALLOWED_FIELDS = frozenset({'description', 'account', 'payee', 'kind', 'category', 'amount'})
TEXT_OPS = frozenset({'contains', 'equals', 'startswith', 'regex'})
NUM_OPS = frozenset({'equals', 'gte', 'lte'})
ALLOWED_ACTIONS = frozenset({'category', 'payee', 'note', 'add_tags'})
MAX_RULES = 200
MAX_PATTERN_LEN = 200


def _to_decimal(value: Any) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        return Decimal(str(value).strip().replace(',', '.'))
    except (InvalidOperation, ValueError):
        return None


def validate_rule(rule: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize one rule dictionary."""
    if not isinstance(rule, dict):
        raise ValueError('Kural bir sözlük (dict) olmalı.')
    name = str(rule.get('name') or '').strip()
    if not 1 <= len(name) <= 100:
        raise ValueError('Kural adı 1-100 karakter arasında olmalı.')
    conditions = rule.get('conditions')
    if not isinstance(conditions, list) or not 1 <= len(conditions) <= 10:
        raise ValueError('Kural en az 1, en fazla 10 koşul içermeli.')
    normalized_conditions = []
    for cond in conditions:
        if not isinstance(cond, dict):
            raise ValueError('Koşul geçersiz.')
        field = str(cond.get('field') or '')
        op = str(cond.get('op') or '')
        value = cond.get('value')
        if field not in ALLOWED_FIELDS:
            raise ValueError(f'Desteklenmeyen alan: {field}')
        if field == 'amount':
            if op not in NUM_OPS or _to_decimal(value) is None:
                raise ValueError('Tutar koşulu için geçerli sayısal operatör/değer gerekli.')
            normalized_conditions.append({'field': field, 'op': op, 'value': str(_to_decimal(value))})
        else:
            text_val = str(value or '')
            if op not in TEXT_OPS or not text_val or len(text_val) > MAX_PATTERN_LEN:
                raise ValueError(f'Geçersiz metin koşulu: {field} {op}')
            if op == 'regex':
                try:
                    re.compile(text_val, re.IGNORECASE)
                except re.error as exc:
                    raise ValueError(f'Geçersiz regex deseni: {exc}') from exc
            normalized_conditions.append({'field': field, 'op': op, 'value': text_val})

    actions = rule.get('actions')
    if not isinstance(actions, dict) or not actions:
        raise ValueError('Kural en az 1 eylem içermeli.')
    unknown = set(actions) - ALLOWED_ACTIONS
    if unknown:
        raise ValueError(f'Desteklenmeyen eylem(ler): {sorted(unknown)}')
    normalized_actions: dict[str, Any] = {}
    for key in ('category', 'payee', 'note'):
        if key in actions and actions[key] is not None:
            normalized_actions[key] = str(actions[key]).strip()[:200]
    if 'add_tags' in actions:
        raw_tags = actions['add_tags']
        if not isinstance(raw_tags, list) or len(raw_tags) > 20:
            raise ValueError('add_tags en fazla 20 etiket içeren bir liste olmalı.')
        normalized_actions['add_tags'] = [str(t).strip()[:40] for t in raw_tags if str(t).strip()]

    return {
        'name': name,
        'enabled': bool(rule.get('enabled', True)),
        'match': 'any' if rule.get('match') == 'any' else 'all',
        'priority': int(rule.get('priority', 100)),
        'stop_on_match': bool(rule.get('stop_on_match', False)),
        'conditions': normalized_conditions,
        'actions': normalized_actions,
    }


def _condition_matches(tx: dict[str, Any], cond: dict[str, Any]) -> bool:
    field = cond['field']
    op = cond['op']
    target = cond['value']
    if field == 'amount':
        actual = _to_decimal(tx.get('amount'))
        expected = _to_decimal(target)
        if actual is None or expected is None:
            return False
        if op == 'equals':
            return actual == expected
        if op == 'gte':
            return actual >= expected
        if op == 'lte':
            return actual <= expected
        return False
    actual_text = str(tx.get(field) or '')
    if op == 'contains':
        return target.casefold() in actual_text.casefold()
    if op == 'equals':
        return actual_text.casefold() == target.casefold()
    if op == 'startswith':
        return actual_text.casefold().startswith(target.casefold())
    if op == 'regex':
        return re.search(target, actual_text, re.IGNORECASE) is not None
    return False


def apply_rules_to_transaction(tx: dict[str, Any], rules: list[dict[str, Any]]) -> tuple[dict[str, Any], list[str]]:
    """Return a new transaction dict with matching rules applied and matched rule names."""
    valid_rules = sorted(
        (validate_rule(r) for r in rules[:MAX_RULES]),
        key=lambda r: (r['priority'], r['name'].casefold()),
    )
    updated = dict(tx)
    existing_tags = list(updated.get('tags') or [])
    matched: list[str] = []

    for rule in valid_rules:
        if not rule['enabled']:
            continue
        checks = (_condition_matches(updated, cond) for cond in rule['conditions'])
        hit = any(checks) if rule['match'] == 'any' else all(checks)
        if not hit:
            continue
        matched.append(rule['name'])
        actions = rule['actions']
        for key in ('category', 'payee', 'note'):
            if key in actions:
                updated[key] = actions[key]
        if 'add_tags' in actions:
            for tag in actions['add_tags']:
                if tag not in existing_tags:
                    existing_tags.append(tag)
        if rule['stop_on_match']:
            break

    if existing_tags or 'tags' in tx:
        updated['tags'] = existing_tags
    return updated, matched


def apply_rules(transactions: list[dict[str, Any]], rules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Apply validated rules across a batch of transactions without mutating inputs."""
    results: list[dict[str, Any]] = []
    for tx in transactions:
        updated, matched = apply_rules_to_transaction(tx, rules)
        results.append({'transaction': updated, 'matched_rules': matched})
    return results


def transaction_fingerprint(tx: dict[str, Any]) -> str:
    """Stable SHA-256 fingerprint for duplicate bank-import detection."""
    date_part = str(tx.get('date') or '').strip()[:10]
    amount = _to_decimal(tx.get('amount'))
    amount_part = f'{amount:.2f}' if amount is not None else str(tx.get('amount') or '').strip()
    desc_part = re.sub(r'\s+', ' ', str(tx.get('description') or '').strip().casefold())
    account_part = str(tx.get('account') or '').strip().casefold()
    raw = '\0'.join((date_part, amount_part, desc_part, account_part))
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def find_duplicate_transactions(
    transactions: list[dict[str, Any]],
    *,
    existing_transactions: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Identify duplicate transactions within a batch or against existing records."""
    seen: dict[str, str] = {}
    for item in existing_transactions or ():
        fp = transaction_fingerprint(item)
        seen.setdefault(fp, 'existing')
    duplicates: list[dict[str, Any]] = []
    for idx, tx in enumerate(transactions):
        fp = transaction_fingerprint(tx)
        if fp in seen:
            duplicates.append({
                'index': idx,
                'fingerprint': fp,
                'reason': 'existing' if seen[fp] == 'existing' else f'duplicate_of_{seen[fp]}',
                'transaction': dict(tx),
            })
        else:
            seen[fp] = str(idx)
    return duplicates
