"""Batch evaluation: citation coverage and escalation correctness.

Each ticket is sent to the LLM individually (one SupportTicket per run_ticket call).
The JSON file is only read from disk to build those tickets; the model never receives
the full file at once. Batching here controls *when we print* and *progress UI*, not
payload size to the API.
"""

from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from orchestrator.crew import run_ticket  # noqa: E402
from orchestrator.text_format import format_resolution_text  # noqa: E402
from schemas.input_schema import OrderContext, SupportTicket  # noqa: E402


def _has_unsupported_claim(data: dict) -> bool:
    """
    Heuristic unsupported-claim detector for assignment reporting.

    A run is counted as unsupported when any of these hold:
    - compliance checker flags unsupported content/hallucination
    - approve/deny/partial appears without citations outside NOT IN POLICY path
    """
    if not bool(data.get("compliance_all_supported", True)):
        return True
    if bool(data.get("compliance_hallucination", False)):
        return True

    decision = str(data.get("decision", "")).strip().lower()
    citations = data.get("citations") or []
    rationale = str(data.get("rationale", "") or "")
    not_in_policy = "NOT IN POLICY" in rationale.upper()
    if decision in {"approve", "deny", "partial"} and not citations and not not_in_policy:
        return True
    return False


def _fmt_elapsed(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f}s"
    m, s = divmod(int(seconds), 60)
    if m < 60:
        return f"{m}m {s:02d}s"
    h, m = divmod(m, 60)
    return f"{h}h {m}m {s:02d}s"


def _ticket_from_raw(t: dict) -> SupportTicket:
    oc = OrderContext(**t["order_context"])
    return SupportTicket(
        ticket_id=t["ticket_id"],
        ticket_text=t["ticket_text"],
        order_context=oc,
    )


def _accumulate_metrics(
    t: dict,
    data: dict,
    results: list[dict[str, Any]],
    citation_hits: list[int],
    unsupported_claim_hits: list[int],
    correct_escalations: list[int],
    escalation_cases: list[int],
    category_counts: dict[str, int],
) -> None:
    """Mutate counters via single-element lists so we can pass ints by reference."""
    has_citations = len(data.get("citations", [])) > 0
    if has_citations:
        citation_hits[0] += 1
    if _has_unsupported_claim(data):
        unsupported_claim_hits[0] += 1

    expected = t["expected_decision"]
    got = data.get("decision")
    if isinstance(got, str):
        got_norm = got
    else:
        got_norm = getattr(got, "value", str(got))

    cat = t.get("category", "standard")
    if cat in category_counts:
        category_counts[cat] += 1
    if cat in ("conflict", "not_in_policy"):
        escalation_cases[0] += 1
        if got_norm in ("needs_escalation", "needs_more_info"):
            correct_escalations[0] += 1

    results.append(
        {
            "ticket_id": t["ticket_id"],
            "category": cat,
            "expected": expected,
            "got": got_norm,
            "has_citations": has_citations,
            "compliance_passed": data.get("compliance_passed"),
        }
    )


def _build_report(
    total: int,
    category_counts: dict[str, int],
    citation_hits: int,
    unsupported_claim_hits: int,
    correct_escalations: int,
    escalation_cases: int,
    results: list[dict[str, Any]],
    *,
    status: str = "complete",
    error: str | None = None,
) -> dict[str, Any]:
    esc_denom = escalation_cases if escalation_cases else 1
    report: dict[str, Any] = {
        "status": status,
        "ticket_count": total,
        "completed_count": len(results),
        "category_counts": category_counts,
        "citation_coverage_rate": f"{citation_hits / completed * 100:.1f}%"
        if (completed := len(results))
        else "0.0%",
        "unsupported_claim_rate": f"{unsupported_claim_hits / completed * 100:.1f}%"
        if completed
        else "0.0%",
        "correct_escalation_rate": f"{correct_escalations / esc_denom * 100:.1f}%",
        "escalation_cases_evaluated": escalation_cases,
        "results": results,
        "example_ticket_ids": {
            "exception_handled": "TKT-009",
            "conflict_with_escalation": "TKT-015",
            "abstain_or_need_more_info": "TKT-018",
        },
    }
    if error:
        report["error"] = error
    return report


def _write_outputs(
    root: Path,
    report: dict[str, Any],
    *,
    md_extra: str = "",
) -> Path:
    results_dir = root / "evaluation" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    out_path = results_dir / "eval_report.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    cc = report["category_counts"]
    md_path = results_dir / "eval_report.md"
    status = report.get("status", "complete")
    md_path.write_text(
        "# Evaluation summary\n\n"
        f"- Status: **{status}**\n"
        f"- Tickets completed: **{report.get('completed_count', len(report['results']))}** / "
        f"{report['ticket_count']}\n"
        f"- Category split: standard={cc['standard']}, "
        f"exception_heavy={cc['exception_heavy']}, "
        f"conflict={cc['conflict']}, "
        f"not_in_policy={cc['not_in_policy']}\n"
        f"- Citation coverage: **{report['citation_coverage_rate']}**\n"
        f"- Unsupported claim rate: **{report['unsupported_claim_rate']}**\n"
        f"- Correct escalation rate (conflict + not_in_policy): **{report['correct_escalation_rate']}**\n"
        f"- Escalation-case count: {report['escalation_cases_evaluated']}\n\n"
        "## Example runs\n\n"
        "- Exception handled: `TKT-009`\n"
        "- Conflict with escalation: `TKT-015`\n"
        "- Abstain / need-more-info path: `TKT-018`\n\n"
        f"Full JSON: `evaluation/results/eval_report.json`\n"
        f"{md_extra}",
        encoding="utf-8",
    )
    return out_path


def evaluate(
    project_root: Path | None = None,
    *,
    batch_size: int = 2,
    stop_on_error: bool = True,
    rich_ui: bool = True,
) -> None:
    """
    Run all tickets from evaluation/test_tickets.json.

    - ``batch_size``: after each group of N tickets, print a short batch summary to the terminal.
    - ``stop_on_error``: on API/runtime failure, save partial ``eval_report.json`` and exit (if
      False, record the error on that ticket and continue).
    - ``rich_ui``: animated status (spinner) and elapsed time; use ``False`` for CI/plain logs.
    """
    from bootstrap import ensure_gemini_key, ensure_vector_index  # noqa: E402

    root = project_root or ROOT
    ensure_vector_index(auto_ingest=True)
    ensure_gemini_key()

    tickets_path = root / "evaluation" / "test_tickets.json"
    with open(tickets_path, encoding="utf-8") as f:
        raw_tickets: list[dict] = json.load(f)

    total = len(raw_tickets)
    if total == 0:
        print("No tickets in evaluation/test_tickets.json", file=sys.stderr)
        raise SystemExit(1)

    if batch_size < 1:
        print("--batch-size must be >= 1", file=sys.stderr)
        raise SystemExit(2)

    results: list[dict[str, Any]] = []
    citation_hits = [0]
    unsupported_claim_hits = [0]
    correct_escalations = [0]
    escalation_cases = [0]
    category_counts: dict[str, int] = {
        "standard": 0,
        "exception_heavy": 0,
        "conflict": 0,
        "not_in_policy": 0,
    }

    console = None
    if rich_ui:
        from rich.console import Console

        console = Console()

    t_start = time.perf_counter()
    ti = 0

    def run_one_ticket(t: dict) -> tuple[Any, dict[str, Any], float]:
        ticket = _ticket_from_raw(t)
        t0 = time.perf_counter()
        output = run_ticket(ticket)
        dt = time.perf_counter() - t0
        data = output.model_dump(mode="json")
        return output, data, dt

    def handle_fatal(e: BaseException) -> None:
        err_text = f"{type(e).__name__}: {e}"
        tb = traceback.format_exc()
        partial = _build_report(
            total,
            category_counts,
            citation_hits[0],
            unsupported_claim_hits[0],
            correct_escalations[0],
            escalation_cases[0],
            results,
            status="incomplete",
            error=err_text,
        )
        out_path = _write_outputs(
            root,
            partial,
            md_extra=f"\n## Error (partial run)\n\n```\n{tb}\n```\n",
        )
        if rich_ui and console is not None:
            console.print(f"[bold red]Stopped after {len(results)}/{total} tickets[/]: {e}")
            console.print(f"[dim]Partial report: {out_path}[/]")
        else:
            print(
                f"Stopped after {len(results)}/{total} tickets: {e}\nPartial report: {out_path}",
                file=sys.stderr,
            )
        raise SystemExit(1) from e

    while ti < total:
        batch_end = min(ti + batch_size, total)
        batch = raw_tickets[ti:batch_end]
        batch_label = f"{ti + 1}-{batch_end}"
        batch_wall_start = time.perf_counter()

        batch_rows: list[dict[str, Any]] = []

        for t in batch:
            remaining_after = total - ti - 1
            elapsed = time.perf_counter() - t_start
            tid = t["ticket_id"]

            try:
                if rich_ui and console is not None:
                    from rich.status import Status

                    msg = (
                        f"[bold cyan]{tid}[/]  ·  remaining: [yellow]{remaining_after}[/]  ·  "
                        f"elapsed: [green]{_fmt_elapsed(elapsed)}[/]"
                    )
                    with Status(msg, console=console, spinner="dots12", refresh_per_second=12):
                        _out, data, dt = run_one_ticket(t)
                else:
                    print(
                        f"[{ti + 1}/{total}] {tid}  (remaining {remaining_after}, "
                        f"elapsed {_fmt_elapsed(elapsed)})",
                        file=sys.stderr,
                    )
                    _out, data, dt = run_one_ticket(t)
            except Exception as e:  # noqa: BLE001 — API/network/runtime from crew
                if stop_on_error:
                    handle_fatal(e)
                err_text = f"{type(e).__name__}: {e}"
                results.append(
                    {
                        "ticket_id": tid,
                        "category": t.get("category", "standard"),
                        "expected": t["expected_decision"],
                        "got": None,
                        "has_citations": False,
                        "compliance_passed": None,
                        "error": err_text,
                    }
                )
                batch_rows.append(
                    {
                        "ticket_id": tid,
                        "got": None,
                        "expected": t["expected_decision"],
                        "sec": 0.0,
                        "error": err_text,
                    }
                )
                ti += 1
                if rich_ui and console is not None:
                    console.print(f"[red]Failed {tid}:[/] {e}")
                else:
                    print(f"Failed {tid}: {e}", file=sys.stderr)
                continue

            _accumulate_metrics(
                t,
                data,
                results,
                citation_hits,
                unsupported_claim_hits,
                correct_escalations,
                escalation_cases,
                category_counts,
            )
            got = results[-1]["got"]
            batch_rows.append(
                {
                    "ticket_id": tid,
                    "got": got,
                    "expected": t["expected_decision"],
                    "sec": round(dt, 2),
                    "output": _out,
                }
            )
            ti += 1

        batch_elapsed = time.perf_counter() - batch_wall_start
        if rich_ui and console is not None:
            from rich.markup import escape
            from rich.panel import Panel
            from rich.rule import Rule

            console.print(
                Rule(
                    f"[bold green]Batch {batch_label} complete[/] "
                    f"({_fmt_elapsed(batch_elapsed)} wall time)",
                    style="green",
                )
            )
            for row in batch_rows:
                if row.get("error"):
                    console.print(
                        Panel(
                            escape(str(row["error"])),
                            title=f"[bold red]{row['ticket_id']}[/] — failed",
                            border_style="red",
                        )
                    )
                else:
                    body = format_resolution_text(row["output"], max_rationale_lines=None)
                    exp = row["expected"]
                    got = row["got"]
                    ok = got == exp
                    meta = (
                        f"[dim]Expected decision (dataset):[/] {exp}   "
                        f"[dim]Model decision:[/] {got}   "
                        f"({'[green]match[/]' if ok else '[yellow]mismatch[/]'})"
                    )
                    console.print(
                        Panel(
                            escape(body) + "\n\n" + meta,
                            title=(
                                f"[bold cyan]{row['ticket_id']}[/] · "
                                f"[white]{row['sec']}s[/] model time"
                            ),
                            border_style="cyan",
                            padding=(1, 2),
                        )
                    )
            console.print()
        else:
            print()
            print("=" * 80)
            print(
                f"Batch {batch_label} complete ({_fmt_elapsed(batch_elapsed)} wall time)",
                flush=True,
            )
            print("=" * 80)
            for row in batch_rows:
                if row.get("error"):
                    print(f"\n### {row['ticket_id']} — ERROR\n{row['error']}\n", flush=True)
                else:
                    exp = row["expected"]
                    got = row["got"]
                    ok = got == exp
                    print(
                        f"\n{'─' * 80}\n"
                        f"{row['ticket_id']} · {row['sec']}s · "
                        f"expected={exp} · got={got} · "
                        f"{'match' if ok else 'MISMATCH'}\n"
                        f"{'─' * 80}\n",
                        flush=True,
                    )
                    print(format_resolution_text(row["output"], max_rationale_lines=None), flush=True)
            print()

    any_err = any(r.get("error") for r in results)
    report = _build_report(
        total,
        category_counts,
        citation_hits[0],
        unsupported_claim_hits[0],
        correct_escalations[0],
        escalation_cases[0],
        results,
        status="complete_with_errors" if any_err else "complete",
    )
    out_path = _write_outputs(root, report)
    total_elapsed = time.perf_counter() - t_start

    if rich_ui and console is not None:
        console.print(
            f"[bold green]Done[/]  {total} tickets in [cyan]{_fmt_elapsed(total_elapsed)}[/]  →  {out_path}"
        )
    else:
        print(f"Done {total} tickets in {_fmt_elapsed(total_elapsed)} → {out_path}")

    print(f"Citation coverage: {report['citation_coverage_rate']}")
    print(f"Unsupported claim rate: {report['unsupported_claim_rate']}")
    print(f"Correct escalation rate: {report['correct_escalation_rate']}")
    print(f"Full report saved to {out_path}")


if __name__ == "__main__":
    evaluate()
