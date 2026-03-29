"""Unit tests for JSON extraction helpers."""

from __future__ import annotations

from orchestrator.json_extract import extract_json_list, extract_json_object


def test_extract_json_object_plain() -> None:
    assert extract_json_object('{"a": 1}') == {"a": 1}


def test_extract_json_object_fenced() -> None:
    raw = 'Here is the result:\n```\n{"issue_type": "refund", "confidence": 0.9}\n```'
    out = extract_json_object(raw)
    assert out["issue_type"] == "refund"


def test_extract_json_list() -> None:
    assert extract_json_list('["a", "b"]') == ["a", "b"]
