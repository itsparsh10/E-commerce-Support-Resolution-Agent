"""Extract JSON objects from LLM output."""

from __future__ import annotations

import json
import re


def extract_json_object(text: str) -> dict:
    """Parse first JSON object from model output."""
    if not text:
        raise ValueError("Empty model output")
    s = text.strip()
    if s.startswith("{"):
        try:
            return json.loads(s)
        except json.JSONDecodeError:
            pass
    match = re.search(r"\{[\s\S]*\}", s)
    if not match:
        raise ValueError(f"No JSON object found in: {s[:500]}")
    return json.loads(match.group())


def extract_json_list(text: str) -> list:
    """Parse first JSON array from model output."""
    s = text.strip()
    if s.startswith("["):
        try:
            return json.loads(s)
        except json.JSONDecodeError:
            pass
    match = re.search(r"\[[\s\S]*\]", s)
    if not match:
        raise ValueError(f"No JSON array found in: {s[:500]}")
    return json.loads(match.group())
