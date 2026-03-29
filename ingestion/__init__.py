"""Ingestion: load → chunk (tiktoken) → index (FAISS + sentence-transformers)."""

from ingestion.chunker import chunk_documents
from ingestion.indexer import build_index, load_index, search
from ingestion.loader import load_documents

__all__ = ["load_documents", "chunk_documents", "build_index", "load_index", "search"]
