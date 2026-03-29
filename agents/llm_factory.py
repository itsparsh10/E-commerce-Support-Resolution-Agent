"""Shared LangChain chat model (Google Gemini)."""

from __future__ import annotations

import os
from typing import Any

from langchain_google_genai import ChatGoogleGenerativeAI


def get_crew_llm(*, temperature: float = 0.0):
    """CrewAI `Agent` requires `crewai.llm.LLM` (or model string), not LangChain chat models."""
    from crewai.llm import LLM

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Set GEMINI_API_KEY in your environment or .env file.")
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    if "/" in model:
        model = model.split("/", 1)[-1]
    return LLM(model=model, api_key=api_key, temperature=temperature)


def message_text(response: Any) -> str:
    """Normalize LangChain / Gemini chat responses to plain text for JSON parsing."""
    if response is None:
        return ""
    content = getattr(response, "content", response)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and "text" in block:
                parts.append(str(block["text"]))
        return "".join(parts) if parts else str(content)
    return str(content)


def get_chat_llm(*, temperature: float = 0.0) -> ChatGoogleGenerativeAI:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Set GEMINI_API_KEY in your environment or .env file.")
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    if "/" in model:
        model = model.split("/", 1)[-1]
    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=api_key,
        temperature=temperature,
    )
