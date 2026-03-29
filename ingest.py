#!/usr/bin/env python3
"""Build chunks.json and FAISS vector store from data/raw. Run from project root: python ingest.py"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingestion.chunker import chunk_documents
from ingestion.indexer import build_index
from ingestion.loader import load_documents


def main() -> None:
    raw_dir = ROOT / "data" / "raw"
    processed = ROOT / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)

    docs = load_documents(str(raw_dir))
    chunks = chunk_documents(docs)

    chunks_path = processed / "chunks.json"
    chunks_path.write_text(json.dumps(chunks, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {chunks_path}")

    build_index(chunks, index_dir=str(ROOT / "vectorstore"))
    print("Done. Vector store ready.")


if __name__ == "__main__":
    main()
