"""HTTP API for ticket resolution. Start with: python run.py --serve"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("PROJECT_ROOT", str(ROOT))

from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from fastapi import FastAPI, HTTPException

from bootstrap import build_index_if_missing, vector_index_ready
from schemas.input_schema import SupportTicket
from schemas.output_schema import ResolutionOutput


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    if not vector_index_ready(ROOT):
        build_index_if_missing()
    yield


app = FastAPI(
    title="E-commerce Support Agent",
    description="Resolve support tickets using RAG + Gemini (see README).",
    version="0.1.0",
    lifespan=_lifespan,
)


@app.get("/health")
def health() -> dict:
    ready = vector_index_ready(ROOT)
    has_key = bool(os.getenv("GEMINI_API_KEY"))
    return {"status": "ok" if ready and has_key else "degraded", "index_ready": ready, "gemini_configured": has_key}


@app.post("/v1/resolve", response_model=ResolutionOutput)
def resolve(ticket: SupportTicket) -> ResolutionOutput:
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is not set. Add it to .env (see .env.example).",
        )
    if not vector_index_ready(ROOT):
        raise HTTPException(
            status_code=503,
            detail="Vector index missing. Run: python ingest.py or python run.py (auto-ingest).",
        )
    from orchestrator.crew import run_ticket

    try:
        return run_ticket(ticket)
    except RuntimeError as e:
        if "GEMINI_API_KEY" in str(e):
            raise HTTPException(status_code=503, detail=str(e)) from e
        raise HTTPException(status_code=500, detail=str(e)) from e
