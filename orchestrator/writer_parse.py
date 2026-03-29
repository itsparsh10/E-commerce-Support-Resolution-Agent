"""Parse resolution writer LLM output (MACHINE_JSON line + fallbacks)."""

from __future__ import annotations

import json
import re
from typing import Any

from orchestrator.json_extract import extract_json_object


def parse_writer_llm_output(text: str) -> dict[str, Any]:
    """Prefer MACHINE_JSON: line; else first JSON object in text."""
    s = (text or "").strip()
    if "MACHINE_JSON:" in s:
        tail = s.split("MACHINE_JSON:", 1)[1].strip()
        m = re.search(r"\{[\s\S]*\}", tail)
        if m:
            try:
                return json.loads(m.group())
            except json.JSONDecodeError:
                pass
    try:
        return extract_json_object(s)
    except (ValueError, json.JSONDecodeError):
        return {
            "decision": "needs_escalation",
            "rationale": "Failed to parse writer output.",
            "citations": [],
            "customer_response": "",
            "internal_notes": "",
            "classification": "other",
            "confidence": 0.0,
            "clarifying_questions": [],
            "compliance_all_supported": False,
            "compliance_hallucination": True,
        }
