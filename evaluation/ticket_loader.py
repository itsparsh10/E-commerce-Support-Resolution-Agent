"""Load evaluation tickets from evaluation/test_tickets.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from schemas.input_schema import OrderContext, SupportTicket


def test_tickets_path(project_root: Path) -> Path:
    return project_root / "evaluation" / "test_tickets.json"


def load_test_ticket_dicts(project_root: Path) -> list[dict]:
    path = test_tickets_path(project_root)
    if not path.is_file():
        print(f"Missing {path}", file=sys.stderr)
        raise SystemExit(1)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("test_tickets.json must be a JSON array")
    return data


def support_ticket_from_eval_dict(row: dict) -> SupportTicket:
    """Build a SupportTicket from one evaluation/test_tickets.json object."""
    oc = OrderContext(**row["order_context"])
    return SupportTicket(
        ticket_id=row["ticket_id"],
        ticket_text=row["ticket_text"],
        order_context=oc,
    )


def get_ticket_by_id(project_root: Path, ticket_id: str) -> tuple[dict, SupportTicket]:
    """Return raw row + SupportTicket. ticket_id is case-insensitive."""
    want = ticket_id.strip().upper()
    for row in load_test_ticket_dicts(project_root):
        if str(row.get("ticket_id", "")).strip().upper() == want:
            return row, support_ticket_from_eval_dict(row)
    print(f"Unknown ticket_id {ticket_id!r}. Use --list-tickets to see IDs.", file=sys.stderr)
    raise SystemExit(1)


def get_ticket_by_index(project_root: Path, index: int) -> tuple[dict, SupportTicket]:
    """
    1-based index into evaluation/test_tickets.json (1 = first ticket).
    """
    rows = load_test_ticket_dicts(project_root)
    if index < 1 or index > len(rows):
        print(
            f"ticket-index must be 1–{len(rows)} (got {index}).",
            file=sys.stderr,
        )
        raise SystemExit(1)
    row = rows[index - 1]
    return row, support_ticket_from_eval_dict(row)


def format_ticket_catalog(project_root: Path) -> str:
    lines: list[str] = []
    for i, row in enumerate(load_test_ticket_dicts(project_root), start=1):
        tid = row.get("ticket_id", "?")
        cat = row.get("category", "")
        desc = row.get("description", "")
        lines.append(f"  {i:2d}.  {tid}  [{cat}]  {desc}")
    return "\n".join(lines)
