"""FAISS index with sentence-transformers embeddings (local, no API key)."""

from __future__ import annotations

import pickle
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# WHY this embedding model:
# all-MiniLM-L6-v2 is fast, small (80MB), and produces strong
# semantic embeddings for English policy text. No API key needed.
# For production, swap to text-embedding-3-small (OpenAI) or Gemini embeddings for better quality.

MODEL_NAME = "all-MiniLM-L6-v2"

_project_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _project_model
    if _project_model is None:
        _project_model = SentenceTransformer(MODEL_NAME)
    return _project_model


def build_index(
    chunks: list[dict],
    index_dir: str | Path = "vectorstore",
) -> tuple[faiss.Index, list[dict]]:
    index_path = Path(index_dir)
    index_path.mkdir(parents=True, exist_ok=True)

    model = _get_model()
    texts = [c["text"] for c in chunks]

    print("Embedding chunks... (this may take a minute on first run)")
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32)
    embeddings = np.array(embeddings, dtype="float32")

    faiss.normalize_L2(embeddings)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    faiss.write_index(index, str(index_path / "index.faiss"))
    with open(index_path / "index.pkl", "wb") as f:
        pickle.dump(chunks, f)

    meta = {"model_name": MODEL_NAME, "chunk_count": len(chunks)}
    with open(index_path / "meta.pkl", "wb") as f:
        pickle.dump(meta, f)

    print(f"Index built: {index.ntotal} vectors, dim={dim}")
    return index, chunks


def load_index(index_dir: str | Path = "vectorstore") -> tuple[faiss.Index, list[dict]]:
    index_path = Path(index_dir)
    index = faiss.read_index(str(index_path / "index.faiss"))
    with open(index_path / "index.pkl", "rb") as f:
        chunks = pickle.load(f)
    return index, chunks


def search(
    query: str,
    index: faiss.Index,
    chunks: list[dict],
    top_k: int = 5,
) -> list[dict]:
    model = _get_model()
    q_emb = model.encode([query], normalize_embeddings=True).astype("float32")
    faiss.normalize_L2(q_emb)
    scores, indices = index.search(q_emb, top_k)

    results: list[dict] = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0:
            continue
        result = dict(chunks[idx])
        result["relevance_score"] = float(score)
        results.append(result)
    return results
