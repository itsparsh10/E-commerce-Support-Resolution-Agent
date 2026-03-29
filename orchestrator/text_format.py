"""Human-readable resolution report (recruiter-friendly, fully driven by ResolutionOutput)."""

from __future__ import annotations

import re

from schemas.output_schema import Decision, IssueType, ResolutionOutput

_HTML_TAG = re.compile(r"<[^>]+>")


def strip_html(text: str) -> str:
    """Remove HTML tags; model should not emit HTML, but this keeps output safe for plain text."""
    if not text:
        return ""
    return _HTML_TAG.sub("", text).strip()


def _display_classification(o: ResolutionOutput) -> str:
    c = o.classification
    raw = c.value if isinstance(c, IssueType) else str(c)
    # Title Case: refund → Refund; multiword enums → Title Case
    return raw.replace("_", " ").strip().title()


def _display_decision(o: ResolutionOutput) -> str:
    d = o.decision
    raw = d.value if isinstance(d, Decision) else str(d)
    labels = {
        "approve": "Approve",
        "deny": "Deny",
        "partial": "Partial",
        "needs_more_info": "Needs More Info",
        "needs_escalation": "Needs Escalation",
    }
    return labels.get(raw, raw.replace("_", " ").title())


def _truncate_rationale(text: str, max_lines: int = 5) -> str:
    text = strip_html(text)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) <= max_lines:
        return "\n".join(lines) if lines else "(No rationale provided.)"
    return "\n".join(lines[:max_lines])


def _format_clarifying(questions: list[str]) -> str:
    qs = [strip_html(q) for q in questions if str(q).strip()]
    if not qs:
        return "- None"
    return "\n".join(f"- {q}" for q in qs)


def _format_citations(citations: list[str], max_citations: int = 4) -> str:
    cites = [strip_html(c) for c in citations if c and str(c).strip()]
    cites = cites[:max_citations]
    if not cites:
        return "- None"
    return "\n".join(f"- {c}" for c in cites)


def _format_internal_notes(text: str) -> str:
    text = strip_html(text)
    if not text.strip():
        return "- None"
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if all(ln.startswith(("-", "*", "•")) for ln in lines) and len(lines) > 0:
        out = []
        for ln in lines:
            ln = ln.lstrip("-*• ").strip()
            out.append(f"- {ln}")
        return "\n".join(out)
    # Single paragraph → one bullet for scanability
    return f"- {text.strip()}"


def format_resolution_text(
    o: ResolutionOutput,
    *,
    max_rationale_lines: int | None = 5,
) -> str:
    """
    Plain-text report: sections and labels match the submission template.
    All content comes from the pipeline output (no hardcoded ticket text).

    ``max_rationale_lines``: pass ``None`` to print the full rationale (e.g. batch eval);
    default ``5`` keeps CLI output shorter for single runs.
    """
    cls = _display_classification(o)
    dec = _display_decision(o)
    conf = float(o.confidence)

    if max_rationale_lines is None:
        rationale = strip_html(o.rationale).strip() or "(No rationale provided.)"
    else:
        rationale = _truncate_rationale(o.rationale, max_lines=max_rationale_lines)
    cites = _format_citations(list(o.citations))
    qs = _format_clarifying(list(o.clarifying_questions))
    cust = strip_html(o.customer_response) or "(No customer response.)"
    notes = _format_internal_notes(o.internal_notes)

    supported = "Yes" if o.compliance_all_supported else "No"
    halluc = "Yes" if o.compliance_hallucination else "No"

    parts = [
        f"Classification: {cls} (Confidence: {conf:.2f})",
        "",
        "Clarifying Questions:",
        qs,
        "",
        f"Decision: {dec}",
        "",
        "Rationale:",
        rationale,
        "",
        "Citations:",
        cites,
        "",
        "Customer Response:",
        cust,
        "",
        "Next Steps / Internal Notes:",
        notes,
        "",
        "Compliance Check:",
        f"- All claims supported by policy: {supported}",
        f"- Hallucination detected: {halluc}",
    ]

    notes_tail = strip_html(o.compliance_notes)
    if notes_tail:
        tail = notes_tail.replace("\n", " ").strip()
        if len(tail) > 280:
            tail = tail[:277] + "..."
        parts.append(f"- Additional review: {tail}")

    return "\n".join(parts)
