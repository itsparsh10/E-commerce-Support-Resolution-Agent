"""Token-based chunking with overlap for policy text."""

from __future__ import annotations

import tiktoken

# WHY these settings:
# chunk_size=400 tokens — large enough to contain a complete policy clause
#   with context, small enough to stay semantically focused.
# overlap=80 tokens — ~20% overlap prevents clause splitting at boundaries
#   and preserves context when a rule spans the end of one chunk.


def chunk_documents(
    docs: list[dict],
    chunk_size: int = 400,
    overlap: int = 80,
) -> list[dict]:
    enc = tiktoken.get_encoding("cl100k_base")
    chunks: list[dict] = []

    for doc in docs:
        tokens = enc.encode(doc["text"])
        start = 0
        chunk_id = 0

        while start < len(tokens):
            end = min(start + chunk_size, len(tokens))
            chunk_tokens = tokens[start:end]
            chunk_text = enc.decode(chunk_tokens)

            chunks.append(
                {
                    "chunk_id": f"{doc['source']}::chunk_{chunk_id}",
                    "source": doc["source"],
                    "doc_title": doc["source"].replace(".txt", "").replace(".pdf", "").replace(".html", ""),
                    "source_path": doc["source_path"],
                    "text": chunk_text,
                    "token_count": len(chunk_tokens),
                }
            )

            start += chunk_size - overlap
            chunk_id += 1

    print(f"Created {len(chunks)} chunks from {len(docs)} documents.")
    return chunks
