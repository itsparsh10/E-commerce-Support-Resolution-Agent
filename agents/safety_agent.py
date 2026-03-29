"""Programmatic safety checks on draft resolutions (grounding + citations)."""

from __future__ import annotations

from typing import Any


def _allowed_chunk_refs(merged_chunks: list[dict]) -> set[str]:
    out: set[str] = set()
    for c in merged_chunks:
        cid = str(c.get("chunk_id", "")).strip()
        src = str(c.get("source", "")).strip()
        if cid:
            out.add(cid)
        if src and cid:
            out.add(f"{src}::{cid.split('::')[-1]}" if "::" in cid else f"{src}::{cid}")
    return out


def validate_resolution_safety(
    draft: dict[str, Any],
    merged_chunks: list[dict],
) -> tuple[str, str]:
    """
    Returns ("OK", "") or ("REWRITE_REQUIRED", reason).
    - Reject approve/deny/partial with zero citations (unless NOT IN POLICY path).
    - Reject citation strings that do not match retrieved chunk ids.
    """
    rationale = str(draft.get("rationale", "") or "")
    not_in_policy = "NOT IN POLICY" in rationale.upper()

    decision = str(draft.get("decision", "")).lower().strip()
    cites_raw = draft.get("citations")
    cites: list[str] = []
    if isinstance(cites_raw, list):
        for x in cites_raw:
            if isinstance(x, str) and x.strip():
                cites.append(x.strip())
            elif isinstance(x, dict):
                # legacy shape
                dt = str(x.get("doc_title", "") or x.get("source", ""))
                cid = str(x.get("chunk_id", ""))
                if dt and cid:
                    cites.append(f"{dt}::{cid.split('::')[-1]}" if "::" not in cid else cid)
                elif cid:
                    cites.append(cid)

    allowed = _allowed_chunk_refs(merged_chunks)

    if not_in_policy:
        return "OK", ""

    if decision in ("approve", "deny", "partial") and len(cites) == 0:
        return "REWRITE_REQUIRED", "approve/deny/partial requires at least one citation"

    for ref in cites:
        if ref.lower() in ("none", "n/a"):
            continue
        ok = ref in allowed or any(a == ref or ref in a or a.endswith(ref) for a in allowed if a)
        if not ok:
            return "REWRITE_REQUIRED", f"unsupported citation not in retrieved context: {ref}"

    return "OK", ""
