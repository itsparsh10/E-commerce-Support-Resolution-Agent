"""Load policy documents from data/raw (recursive)."""

from __future__ import annotations

from pathlib import Path

from bs4 import BeautifulSoup
from pypdf import PdfReader


def load_documents(raw_dir: str) -> list[dict]:
    """Load all .txt, .pdf, .html files from raw_dir."""
    docs: list[dict] = []
    raw_path = Path(raw_dir)
    for path in raw_path.glob("**/*"):
        if not path.is_file():
            continue
        if path.suffix == ".txt":
            text = path.read_text(encoding="utf-8")
        elif path.suffix == ".pdf":
            reader = PdfReader(str(path))
            text = "\n".join(
                p.extract_text() or "" for p in reader.pages
            )
        elif path.suffix in (".html", ".htm"):
            soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
            text = soup.get_text(separator="\n")
        else:
            continue

        docs.append(
            {
                "source": path.name,
                "source_path": str(path.resolve()),
                "text": text.strip(),
            }
        )

    print(f"Loaded {len(docs)} documents.")
    return docs
