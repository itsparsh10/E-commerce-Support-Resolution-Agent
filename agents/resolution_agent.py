"""Resolution writer prompt loader — text lives in ``prompts/writer_prompt.txt``."""

from __future__ import annotations

from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]


def get_resolution_writer_prompt() -> str:
    """Return the strict structured resolution prompt (same file the pipeline uses)."""
    return (_ROOT / "prompts" / "writer_prompt.txt").read_text(encoding="utf-8")
