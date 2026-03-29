#!/usr/bin/env python3
"""Entry point after you activate the project venv: load .env, ingest if needed, run ticket or API."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _ensure_env_file() -> None:
    """If .env is missing, copy from .env.example once and exit (add GEMINI_API_KEY, then re-run)."""
    env_path = ROOT / ".env"
    example = ROOT / ".env.example"
    if env_path.is_file():
        return
    if example.is_file():
        shutil.copy(example, env_path)
        print("Created .env from .env.example. Add GEMINI_API_KEY, then run again.", file=sys.stderr)
        sys.exit(1)
    print("Missing .env — copy .env.example to .env and set GEMINI_API_KEY.", file=sys.stderr)
    sys.exit(1)


SAMPLE_TICKET = {
    "ticket_id": "TKT-001",
    "ticket_text": (
        "My order arrived late and the cookies are completely melted. "
        "I want a full refund AND to keep the item. This is unacceptable."
    ),
    "order_context": {
        "order_id": "ORD-9921",
        "order_date": "2024-11-01",
        "delivery_date": "2024-11-08",
        "item_category": "perishable",
        "fulfillment_type": "first_party",
        "shipping_region": "US-TX",
        "order_status": "delivered",
        "payment_method": "credit_card",
        "item_marked_final_sale": False,
        "item_opened": True,
    },
}


def main() -> None:
    os.chdir(ROOT)
    os.environ.setdefault("PROJECT_ROOT", str(ROOT))
    os.environ.setdefault("CREWAI_TRACING_ENABLED", "false")

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    parser = argparse.ArgumentParser(
        description="E-commerce support agent: ingest if needed, resolve sample ticket, or serve HTTP API."
    )
    parser.add_argument(
        "--ingest",
        action="store_true",
        help="Only build data/processed/chunks.json and vectorstore/ (no LLM).",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Start HTTP API (FastAPI + uvicorn). Implies auto-ingest if index is missing.",
    )
    parser.add_argument(
        "--no-auto-ingest",
        action="store_true",
        help="Do not run ingest when index is missing (fail fast instead).",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind address for --serve (default: 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for --serve (default: 8000).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print structured JSON instead of plain-text report (default: plain text).",
    )
    parser.add_argument(
        "--list-tickets",
        action="store_true",
        help="List ticket IDs from evaluation/test_tickets.json and exit (no API key required).",
    )
    parser.add_argument(
        "--ticket-id",
        metavar="TKT-XXX",
        default=None,
        help="Resolve a case from evaluation/test_tickets.json by ID (e.g. TKT-009).",
    )
    parser.add_argument(
        "--ticket-index",
        type=int,
        metavar="N",
        default=None,
        help="Resolve the Nth ticket in evaluation/test_tickets.json (1-based).",
    )
    args = parser.parse_args()

    if args.list_tickets:
        from evaluation.ticket_loader import format_ticket_catalog  # noqa: E402

        print("evaluation/test_tickets.json:\n")
        print(format_ticket_catalog(ROOT))
        return

    if args.ticket_id is not None and args.ticket_index is not None:
        print("Use only one of --ticket-id or --ticket-index.", file=sys.stderr)
        raise SystemExit(2)

    from dotenv import load_dotenv  # noqa: E402

    load_dotenv(ROOT / ".env")
    _ensure_env_file()

    auto_ingest = not args.no_auto_ingest

    from bootstrap import ensure_gemini_key, ensure_vector_index, run_ingest  # noqa: E402

    if args.ingest:
        run_ingest()
        return

    ensure_vector_index(auto_ingest=auto_ingest)

    if args.serve:
        ensure_gemini_key()
        import uvicorn

        uvicorn.run(
            "server:app",
            host=args.host,
            port=args.port,
            factory=False,
            reload=False,
        )
        return

    ensure_gemini_key()
    from orchestrator.crew import run_ticket  # noqa: E402
    from orchestrator.text_format import format_resolution_text  # noqa: E402
    from schemas.input_schema import SupportTicket  # noqa: E402

    if args.ticket_id is not None:
        from evaluation.ticket_loader import get_ticket_by_id  # noqa: E402

        _meta, ticket = get_ticket_by_id(ROOT, args.ticket_id)
    elif args.ticket_index is not None:
        from evaluation.ticket_loader import get_ticket_by_index  # noqa: E402

        _meta, ticket = get_ticket_by_index(ROOT, args.ticket_index)
    else:
        ticket = SupportTicket(**SAMPLE_TICKET)
    result = run_ticket(ticket)
    if args.json:
        print(json.dumps(result.model_dump(mode="json"), indent=2, default=str))
    else:
        print(format_resolution_text(result))


if __name__ == "__main__":
    main()
