"""HTTP layer smoke tests (no Gemini calls). Uses httpx AsyncClient + ASGITransport (httpx 0.28+)."""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("PROJECT_ROOT", str(ROOT))

from server import app  # noqa: E402


async def _get_health() -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        return await client.get("/health")


async def _post_resolve_no_key() -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        return await client.post(
            "/v1/resolve",
            json={
                "ticket_id": "T1",
                "ticket_text": "test",
                "order_context": {
                    "order_id": "O1",
                    "order_date": "2024-01-01",
                    "delivery_date": None,
                    "item_category": "general",
                    "fulfillment_type": "first_party",
                    "shipping_region": "US-CA",
                    "order_status": "delivered",
                    "payment_method": "card",
                    "item_marked_final_sale": False,
                    "item_opened": False,
                },
            },
        )


def test_health_returns_json() -> None:
    r = asyncio.run(_get_health())
    assert r.status_code == 200
    data = r.json()
    assert "index_ready" in data
    assert "gemini_configured" in data


def test_resolve_503_without_key() -> None:
    old = os.environ.pop("GEMINI_API_KEY", None)
    try:
        r = asyncio.run(_post_resolve_no_key())
        assert r.status_code == 503
    finally:
        if old is not None:
            os.environ["GEMINI_API_KEY"] = old
