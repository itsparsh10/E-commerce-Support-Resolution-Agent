"""Ticket loader unit tests (no Gemini)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evaluation.ticket_loader import (  # noqa: E402
    format_ticket_catalog,
    get_ticket_by_id,
    get_ticket_by_index,
    load_test_ticket_dicts,
)


def test_load_twenty_tickets() -> None:
    rows = load_test_ticket_dicts(ROOT)
    assert len(rows) == 20


def test_get_first_by_index() -> None:
    meta, ticket = get_ticket_by_index(ROOT, 1)
    assert meta["ticket_id"] == "TKT-001"
    assert ticket.ticket_id == "TKT-001"


def test_get_by_id_case_insensitive() -> None:
    meta, ticket = get_ticket_by_id(ROOT, "tkt-020")
    assert meta["ticket_id"] == "TKT-020"
    assert "settlement" in ticket.ticket_text.lower()


def test_catalog_non_empty() -> None:
    text = format_ticket_catalog(ROOT)
    assert "TKT-001" in text
    assert "TKT-020" in text


def test_bad_index_exits() -> None:
    with pytest.raises(SystemExit):
        get_ticket_by_index(ROOT, 99)
