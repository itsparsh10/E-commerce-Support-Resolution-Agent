"""Project prerequisites: vector index presence and optional auto-ingest."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def project_root() -> Path:
    env = os.getenv("PROJECT_ROOT")
    if env:
        return Path(env).resolve()
    return ROOT


def vector_index_ready(root: Path | None = None) -> bool:
    base = root or project_root()
    return (base / "vectorstore" / "index.faiss").is_file() and (
        base / "vectorstore" / "index.pkl"
    ).is_file()


def ensure_gemini_key() -> None:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    if not os.getenv("GEMINI_API_KEY"):
        print(
            "Missing GEMINI_API_KEY. Copy .env.example to .env and set your key:\n"
            "  https://aistudio.google.com/apikey",
            file=sys.stderr,
        )
        raise SystemExit(1)


def run_ingest() -> None:
    """Build chunks + FAISS (same as `python ingest.py`)."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from ingest import main as ingest_main  # noqa: WPS433 — after path fix

    ingest_main()


def ensure_vector_index(*, auto_ingest: bool) -> None:
    """Exit with a clear message or run ingest when auto_ingest is True."""
    root = project_root()
    if vector_index_ready(root):
        return
    if auto_ingest:
        print("Vector index not found; running ingest (data/raw → vectorstore)...")
        run_ingest()
        if not vector_index_ready(root):
            print("Ingest finished but index files are still missing.", file=sys.stderr)
            raise SystemExit(1)
        return
    print(
        "Vector index missing. Run:\n"
        "  python ingest.py\n"
        "Or use: python run.py  (builds index automatically)\n",
        file=sys.stderr,
    )
    raise SystemExit(1)


def build_index_if_missing() -> bool:
    """Run ingest when the FAISS index is absent. Returns True if index exists after (re)build."""
    root = project_root()
    if vector_index_ready(root):
        return True
    print("Vector index not found; running ingest (data/raw → vectorstore)...")
    try:
        run_ingest()
    except Exception as exc:
        print(f"Ingest failed: {exc}", file=sys.stderr)
        return False
    return vector_index_ready(root)
