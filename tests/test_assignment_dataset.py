"""Assignment dataset contract tests for evaluation/test_tickets.json."""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evaluation.ticket_loader import load_test_ticket_dicts  # noqa: E402
from schemas.input_schema import SupportTicket  # noqa: E402


REQUIRED_TOP_LEVEL_KEYS = {
    "category",
    "ticket_id",
    "description",
    "expected_decision",
    "ticket_text",
    "order_context",
}

REQUIRED_ORDER_CONTEXT_KEYS = {
    "order_id",
    "order_date",
    "delivery_date",
    "item_category",
    "fulfillment_type",
    "shipping_region",
    "order_status",
    "payment_method",
    "item_marked_final_sale",
    "item_opened",
}

EXPECTED_CATEGORY_SPLIT = {
    "standard": 8,
    "exception_heavy": 6,
    "conflict": 3,
    "not_in_policy": 3,
}

ALLOWED_DECISIONS = {
    "approve",
    "deny",
    "partial",
    "needs_more_info",
    "needs_escalation",
}


def _rows() -> list[dict]:
    return load_test_ticket_dicts(ROOT)


def test_dataset_has_exactly_twenty_tickets() -> None:
    assert len(_rows()) == 20


def test_ticket_ids_are_unique() -> None:
    ids = [str(r.get("ticket_id", "")) for r in _rows()]
    assert len(ids) == len(set(ids))


def test_category_split_matches_assignment_requirement() -> None:
    got = Counter(str(r.get("category", "")) for r in _rows())
    assert dict(got) == EXPECTED_CATEGORY_SPLIT


def test_rows_have_required_top_level_keys() -> None:
    for row in _rows():
        assert REQUIRED_TOP_LEVEL_KEYS.issubset(set(row.keys()))


def test_order_context_has_required_keys() -> None:
    for row in _rows():
        context = row.get("order_context", {})
        assert REQUIRED_ORDER_CONTEXT_KEYS.issubset(set(context.keys()))


def test_expected_decisions_are_valid_labels() -> None:
    for row in _rows():
        assert str(row.get("expected_decision", "")) in ALLOWED_DECISIONS


def test_each_row_is_valid_support_ticket_schema() -> None:
    for row in _rows():
        parsed = SupportTicket(
            ticket_id=row["ticket_id"],
            ticket_text=row["ticket_text"],
            order_context=row["order_context"],
        )
        assert parsed.ticket_id.startswith("TKT-")


def test_tricky_case_presence() -> None:
    cats = Counter(str(r.get("category", "")) for r in _rows())
    assert cats["exception_heavy"] >= 1
    assert cats["conflict"] >= 1
    assert cats["not_in_policy"] >= 1
