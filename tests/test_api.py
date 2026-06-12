import os
os.environ["MOCK_LLM"] = "true"

import pytest
from httpx import AsyncClient, ASGITransport
from api.main import app


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_triage():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(
            "/api/v1/triage",
            json={"message": "I was charged twice for my subscription this month, can I get a refund?"}
        )
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] == "BILLING"
    assert "trace" in data
    assert len(data["trace"]) >= 2


@pytest.mark.asyncio
async def test_triage_validation():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/v1/triage", json={"message": "hi"})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_root_serves_ui():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_metrics():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/api/v1/metrics")
    assert resp.status_code == 200
    assert b"support_tickets_processed_total" in resp.content
