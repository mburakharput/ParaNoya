"""Decimal-safe rollover (envelope) monthly budgeting inspired by Actual Budget."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

ZERO = Decimal('0.00')
QUANT = Decimal('0.01')


def _money(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        return value.quantize(QUANT, rounding=ROUND_HALF_UP)
    if value is None or isinstance(value, bool):
        return ZERO
    try:
        return Decimal(str(value).strip().replace(',', '.')).quantize(QUANT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f'Geçersiz parasal değer: {value!r}') from exc


def calculate_rollover_budget(
    months: list[str],
    allocations: dict[str, dict[str, Any]],
    spending: dict[str, dict[str, Any]],
    *,
    categories: list[str] | None = None,
    carry_overspent: bool = False,
) -> dict[str, dict[str, dict[str, Decimal]]]:
    """Compute monthly envelope balances across ordered YYYY-MM months.

    allocations/spending shape: {month: {category: amount}}.
    Returns: {month: {category: {rollover_in, allocated, spent, available, overspent}}}.
    """
    if categories is None:
        cat_set: set[str] = set()
        for source in (allocations, spending):
            for month_data in source.values():
                cat_set.update(month_data.keys())
        category_list = sorted(cat_set)
    else:
        category_list = list(categories)

    carry: dict[str, Decimal] = {cat: ZERO for cat in category_list}
    report: dict[str, dict[str, dict[str, Decimal]]] = {}

    for month in sorted(months):
        month_alloc = allocations.get(month, {})
        month_spent = spending.get(month, {})
        month_result: dict[str, dict[str, Decimal]] = {}

        for cat in category_list:
            rollover_in = carry[cat]
            allocated = _money(month_alloc.get(cat, ZERO))
            spent = _money(month_spent.get(cat, ZERO))
            available = (rollover_in + allocated - spent).quantize(QUANT, rounding=ROUND_HALF_UP)
            overspent = abs(available) if available < ZERO else ZERO
            month_result[cat] = {
                'rollover_in': rollover_in,
                'allocated': allocated,
                'spent': spent,
                'available': available,
                'overspent': overspent,
            }
            carry[cat] = available if (carry_overspent or available >= ZERO) else ZERO

        report[month] = month_result
    return report
