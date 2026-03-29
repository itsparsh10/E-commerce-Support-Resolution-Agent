"""Orchestration package. Heavy modules (crew, LLM) load only when accessed."""

from __future__ import annotations

from typing import Any

__all__ = ["run_ticket", "direct_retrieval", "validate_evidence"]


def __getattr__(name: str) -> Any:
    if name in __all__:
        from orchestrator import crew

        return getattr(crew, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
