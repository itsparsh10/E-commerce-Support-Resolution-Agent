"""Agent helpers. Submodules load on demand (avoids pulling CrewAI for `agents.llm_factory`)."""

from __future__ import annotations

from typing import Any

__all__ = [
    "get_chat_llm",
    "get_crew_llm",
    "create_triage_agent",
    "create_policy_retriever_agent",
]


def __getattr__(name: str) -> Any:
    if name == "get_chat_llm":
        from agents.llm_factory import get_chat_llm

        return get_chat_llm
    if name == "get_crew_llm":
        from agents.llm_factory import get_crew_llm

        return get_crew_llm
    if name == "create_triage_agent":
        from agents.triage_agent import create_triage_agent

        return create_triage_agent
    if name == "create_policy_retriever_agent":
        from agents.policy_retriever_agent import create_policy_retriever_agent

        return create_policy_retriever_agent
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
