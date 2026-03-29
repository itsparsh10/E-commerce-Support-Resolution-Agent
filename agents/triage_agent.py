"""Triage agent (CrewAI + Gemini)."""

from __future__ import annotations

import crewai_home

crewai_home.ensure()

from crewai import Agent
from crewai.llm import LLM


def create_triage_agent(llm: LLM | None = None) -> Agent:
    if llm is None:
        from agents.llm_factory import get_crew_llm

        llm = get_crew_llm(temperature=0)

    return Agent(
        role="Triage Specialist",
        goal=(
            "Classify support tickets by issue type, identify missing information, "
            "and ask clarifying questions only when truly needed."
        ),
        backstory=(
            "You are a senior e-commerce support triage specialist with 10 years "
            "of experience. You are precise, efficient, and never ask unnecessary questions."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=2,
    )
