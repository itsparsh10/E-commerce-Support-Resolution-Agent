"""Ensure CrewAI can create its application data directory (CI, sandboxes, read-only homes)."""

from __future__ import annotations

import os
from pathlib import Path


def ensure() -> None:
    if os.environ.get("CREWAI_SKIP_HOME_REDIRECT"):
        return
    try:
        import appdirs

        probe = Path(appdirs.user_data_dir("_crewai_write_probe", "CrewAI"))
        probe.mkdir(parents=True, exist_ok=True)
        probe.rmdir()
    except (OSError, ImportError):
        root = Path(__file__).resolve().parent
        fake = root / ".crewai_runtime_home"
        fake.mkdir(parents=True, exist_ok=True)
        os.environ["HOME"] = str(fake)
