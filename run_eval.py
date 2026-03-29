#!/usr/bin/env python3
"""Run evaluation on evaluation/test_tickets.json → evaluation/results/eval_report.json"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Batch or single-ticket evaluation using evaluation/test_tickets.json."
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all evaluation ticket IDs and exit (no Gemini).",
    )
    parser.add_argument(
        "--ticket-id",
        metavar="TKT-XXX",
        default=None,
        help="Evaluate only this ticket ID from the JSON file.",
    )
    parser.add_argument(
        "--ticket-index",
        type=int,
        metavar="N",
        default=None,
        help="Evaluate only the Nth ticket (1-based).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="With single-ticket mode, print full ResolutionOutput JSON.",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=2,
        metavar="N",
        help="Full eval only: print results after each group of N tickets (default: 2).",
    )
    parser.add_argument(
        "--no-rich",
        action="store_true",
        help="Full eval only: plain terminal output (no spinner/tables).",
    )
    parser.add_argument(
        "--continue-on-error",
        action="store_true",
        help="Full eval only: record failures and continue instead of stopping.",
    )
    args = parser.parse_args()

    if args.list:
        from evaluation.ticket_loader import format_ticket_catalog  # noqa: E402

        print("evaluation/test_tickets.json:\n")
        print(format_ticket_catalog(ROOT))
        return

    if args.ticket_id is not None and args.ticket_index is not None:
        print("Use only one of --ticket-id or --ticket-index.", file=sys.stderr)
        raise SystemExit(2)

    from dotenv import load_dotenv  # noqa: E402

    load_dotenv(ROOT / ".env")

    if args.ticket_id is not None or args.ticket_index is not None:
        from bootstrap import ensure_gemini_key, ensure_vector_index  # noqa: E402
        from evaluation.ticket_loader import (  # noqa: E402
            get_ticket_by_id,
            get_ticket_by_index,
        )
        from orchestrator.crew import run_ticket  # noqa: E402
        from orchestrator.text_format import format_resolution_text  # noqa: E402

        ensure_vector_index(auto_ingest=True)
        ensure_gemini_key()

        if args.ticket_id is not None:
            meta, ticket = get_ticket_by_id(ROOT, args.ticket_id)
        else:
            assert args.ticket_index is not None
            meta, ticket = get_ticket_by_index(ROOT, args.ticket_index)

        print(
            f"--- {meta.get('ticket_id')} [{meta.get('category')}] "
            f"expected={meta.get('expected_decision')} ---\n"
            f"{meta.get('description', '')}\n"
        )
        result = run_ticket(ticket)
        if args.json:
            print(json.dumps(result.model_dump(mode="json"), indent=2, default=str))
        else:
            print(format_resolution_text(result))
        return

    from evaluation.evaluator import evaluate  # noqa: E402

    evaluate(
        project_root=ROOT,
        batch_size=max(1, args.batch_size),
        stop_on_error=not args.continue_on_error,
        rich_ui=not args.no_rich,
    )
    print("Also see evaluation/results/eval_report.md")


if __name__ == "__main__":
    main()
