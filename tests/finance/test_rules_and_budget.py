"""Tests for transaction rule engine, duplicate detection, and rollover budget."""
from decimal import Decimal

import pytest

from src.finance.envelope_budget import calculate_rollover_budget
from src.finance.rule_engine import (
    apply_rules,
    find_duplicate_transactions,
    validate_rule,
)


def test_rule_engine_classifies_and_tags_transactions():
    rules = [
        {
            'name': 'Market',
            'priority': 10,
            'conditions': [{'field': 'description', 'op': 'contains', 'value': 'migros'}],
            'actions': {'category': 'Market', 'add_tags': ['gıda']},
        },
        {
            'name': 'Büyük Harcama',
            'priority': 20,
            'conditions': [{'field': 'amount', 'op': 'lte', 'value': '-500'}],
            'actions': {'add_tags': ['incele']},
        },
    ]
    txs = [
        {'date': '2027-01-05', 'description': 'MIGROS TICARET A.S.', 'amount': '-650.50', 'account': 'Kart'},
        {'date': '2027-01-06', 'description': 'Kira', 'amount': '-200', 'account': 'Vadesiz'},
    ]
    results = apply_rules(txs, rules)
    assert results[0]['transaction']['category'] == 'Market'
    assert results[0]['transaction']['tags'] == ['gıda', 'incele']
    assert results[0]['matched_rules'] == ['Market', 'Büyük Harcama']
    assert results[1]['matched_rules'] == []


def test_validate_rule_rejects_invalid_regex():
    with pytest.raises(ValueError, match='regex'):
        validate_rule({
            'name': 'Bozuk',
            'conditions': [{'field': 'description', 'op': 'regex', 'value': '[unclosed'}],
            'actions': {'category': 'X'},
        })


def test_find_duplicate_transactions_detects_internal_and_existing():
    existing = [{'date': '2027-01-01', 'amount': '-100.00', 'description': 'Spotify', 'account': 'Kart'}]
    incoming = [
        {'date': '2027-01-01', 'amount': '-100', 'description': ' spotify ', 'account': 'kart'},
        {'date': '2027-01-02', 'amount': '-50.00', 'description': 'Kahve', 'account': 'Kart'},
        {'date': '2027-01-02', 'amount': '-50.00', 'description': 'Kahve', 'account': 'Kart'},
    ]
    dups = find_duplicate_transactions(incoming, existing_transactions=existing)
    assert len(dups) == 2
    assert dups[0]['reason'] == 'existing'
    assert dups[1]['reason'] == 'duplicate_of_1'


def test_rollover_envelope_budget_decimal_safe():
    months = ['2027-01', '2027-02']
    alloc = {'2027-01': {'Market': '1000', 'Fatura': '500'}, '2027-02': {'Market': '1000', 'Fatura': '500'}}
    spent = {'2027-01': {'Market': '750.25', 'Fatura': '620'}, '2027-02': {'Market': '800', 'Fatura': '400'}}

    no_carry = calculate_rollover_budget(months, alloc, spent, carry_overspent=False)
    assert no_carry['2027-01']['Market']['available'] == Decimal('249.75')
    assert no_carry['2027-02']['Market']['rollover_in'] == Decimal('249.75')
    assert no_carry['2027-02']['Market']['available'] == Decimal('449.75')
    assert no_carry['2027-01']['Fatura']['overspent'] == Decimal('120.00')
    assert no_carry['2027-02']['Fatura']['rollover_in'] == Decimal('0.00')

    with_carry = calculate_rollover_budget(months, alloc, spent, carry_overspent=True)
    assert with_carry['2027-02']['Fatura']['rollover_in'] == Decimal('-120.00')
    assert with_carry['2027-02']['Fatura']['available'] == Decimal('-20.00')
