import asyncio
import logging
from fastapi import APIRouter, BackgroundTasks, HTTPException
from database.db import get_connection, bulk_insert_mentions, execute_query
from collectors.registry import run_all_collectors
from analysis.sentiment import analyze_unscored_mentions
from analysis.domain_quality import score_unscored_domains

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/collect", tags=["collection"])

# Track running collections
_running: dict[int, str] = {}


async def _run_collection(run_id: int) -> None:
    """Background task: run all collectors and save results."""
    conn = await get_connection()
    try:
        _running[run_id] = "collecting"
        mentions = await run_all_collectors()
        mention_dicts = [m.to_dict() for m in mentions]

        _running[run_id] = "saving"
        new_count = await bulk_insert_mentions(mention_dicts, run_id)

        _running[run_id] = "analyzing"
        await analyze_unscored_mentions()
        await score_unscored_domains()

        await conn.execute(
            "UPDATE collection_runs SET finished_at=datetime('now'), status='completed', total_new_items=? WHERE id=?",
            (new_count, run_id),
        )
        await conn.commit()
        _running[run_id] = "completed"
    except Exception as e:
        logger.error(f"Collection run {run_id} failed: {e}")
        try:
            await conn.execute(
                "UPDATE collection_runs SET finished_at=datetime('now'), status='failed', error_message=? WHERE id=?",
                (str(e), run_id),
            )
            await conn.commit()
        except Exception:
            pass
        _running[run_id] = "failed"
    finally:
        await conn.close()


@router.post("", status_code=202)
async def trigger_collection(background_tasks: BackgroundTasks):
    """Trigger a new collection run."""
    conn = await get_connection()
    try:
        cursor = await conn.execute(
            "INSERT INTO collection_runs (status) VALUES ('running')"
        )
        await conn.commit()
        run_id = cursor.lastrowid
    finally:
        await conn.close()

    background_tasks.add_task(_run_collection, run_id)
    return {"run_id": run_id, "status": "running"}


@router.get("/status/{run_id}")
async def collection_status(run_id: int):
    """Get status of a collection run."""
    rows = await execute_query(
        "SELECT * FROM collection_runs WHERE id = ?", (run_id,)
    )
    if not rows:
        raise HTTPException(404, "Run not found")
    row = rows[0]
    phase = _running.get(run_id, row["status"])
    return {**row, "phase": phase}


@router.get("/history")
async def collection_history(limit: int = 20):
    """List recent collection runs."""
    rows = await execute_query(
        "SELECT * FROM collection_runs ORDER BY started_at DESC LIMIT ?", (limit,)
    )
    return rows
