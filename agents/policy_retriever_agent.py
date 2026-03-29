"""Policy retriever agent (CrewAI + Gemini)."""

from __future__ import annotations

import crewai_home

crewai_home.ensure()

from crewai import Agent
from crewai.llm import LLM


def create_policy_retriever_agent(llm: LLM | None = None) -> Agent:
    if llm is None:
        from agents.llm_factory import get_crew_llm

        llm = get_crew_llm(temperature=0)

    return Agent(
        role="Policy Knowledge Retriever",
        goal=(
            "Find and return the most relevant policy excerpts from the knowledge base, "
            "always including source document and chunk ID citations."
        ),
        backstory=(
            "You are a specialist in policy research. You never answer from memory — "
            "you only surface what is in the retrieved documents. "
            "You always cite your sources precisely."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=3,
    )
