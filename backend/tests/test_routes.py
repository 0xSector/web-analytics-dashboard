import pytest
from httpx import AsyncClient, ASGITransport
from app import app
from database.db import execute_insert


@pytest.mark.asyncio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_dashboard_summary_empty():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/dashboard/summary")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_mentions"] == 0
        assert data["new_this_week"] == 0


@pytest.mark.asyncio
async def test_mentions_empty():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/mentions")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 0
        assert data["items"] == []


@pytest.mark.asyncio
async def test_mentions_with_data():
    # Insert test data
    run_id = await execute_insert(
        "INSERT INTO collection_runs (status) VALUES ('completed')"
    )
    await execute_insert(
        """INSERT INTO mentions (collection_run_id, source_type, url, page_title, snippet)
           VALUES (?, 'google', 'https://example.com/1', 'Test Page', 'Test snippet')""",
        (run_id,),
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/mentions")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1
        assert data["items"][0]["page_title"] == "Test Page"


@pytest.mark.asyncio
async def test_mentions_stats():
    run_id = await execute_insert(
        "INSERT INTO collection_runs (status) VALUES ('completed')"
    )
    for i in range(3):
        await execute_insert(
            f"INSERT INTO mentions (collection_run_id, source_type, url, page_title) VALUES (?, 'reddit', 'https://reddit.com/{i}', 'Post {i}')",
            (run_id,),
        )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/mentions/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 3
        assert data["by_source"]["reddit"] == 3


@pytest.mark.asyncio
async def test_backlinks_empty():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/backlinks")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 0


@pytest.mark.asyncio
async def test_collection_history_empty():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/collect/history")
        assert resp.status_code == 200
        assert resp.json() == []


@pytest.mark.asyncio
async def test_collection_status_not_found():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/collect/status/99999")
        assert resp.status_code == 404
