from fastapi import APIRouter, Query
from typing import Optional
from database.db import execute_query

router = APIRouter(prefix="/api/mentions", tags=["mentions"])


@router.get("")
async def list_mentions(
    source: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    sort_by: str = Query("discovered_at", pattern="^(discovered_at|published_at|source_type|page_title)$"),
    sort_dir: str = Query("desc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
):
    """List mentions with filtering, sorting, and pagination."""
    conditions = []
    params = []

    if source:
        conditions.append("m.source_type = ?")
        params.append(source)
    if date_from:
        conditions.append("m.discovered_at >= ?")
        params.append(date_from)
    if date_to:
        conditions.append("m.discovered_at <= ?")
        params.append(date_to)

    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    offset = (page - 1) * page_size

    # Get total count
    count_rows = await execute_query(
        f"SELECT COUNT(*) as total FROM mentions m {where}", tuple(params)
    )
    total = count_rows[0]["total"] if count_rows else 0

    # Get paginated results with sentiment
    rows = await execute_query(
        f"""SELECT m.*, s.score as sentiment_score, s.label as sentiment_label
            FROM mentions m
            LEFT JOIN sentiment_scores s ON m.id = s.mention_id
            {where}
            ORDER BY m.{sort_by} {sort_dir}
            LIMIT ? OFFSET ?""",
        tuple(params) + (page_size, offset),
    )

    # Attach metadata
    for row in rows:
        meta_rows = await execute_query(
            "SELECT key, value FROM mention_metadata WHERE mention_id = ?",
            (row["id"],),
        )
        row["metadata"] = {r["key"]: r["value"] for r in meta_rows}
        if row.get("sentiment_score") is not None:
            row["sentiment"] = {"score": row["sentiment_score"], "label": row["sentiment_label"]}
        else:
            row["sentiment"] = None
        row.pop("sentiment_score", None)
        row.pop("sentiment_label", None)

    return {"items": rows, "total": total, "page": page, "page_size": page_size}


@router.get("/stats")
async def mention_stats():
    """Aggregated mention statistics."""
    by_source = await execute_query(
        "SELECT source_type, COUNT(*) as count FROM mentions GROUP BY source_type ORDER BY count DESC"
    )
    by_date = await execute_query(
        """SELECT date(discovered_at) as date, COUNT(*) as count
           FROM mentions GROUP BY date(discovered_at) ORDER BY date"""
    )
    by_domain = await execute_query(
        """SELECT
             CASE
               WHEN INSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), '/') > 0
               THEN SUBSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), 1, INSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), '/') - 1)
               ELSE REPLACE(REPLACE(url, 'https://', ''), 'http://', '')
             END as domain,
             COUNT(*) as count
           FROM mentions
           GROUP BY domain ORDER BY count DESC LIMIT 20"""
    )
    total_rows = await execute_query("SELECT COUNT(*) as total FROM mentions")
    total = total_rows[0]["total"] if total_rows else 0

    return {
        "total": total,
        "by_source": {r["source_type"]: r["count"] for r in by_source},
        "by_date": by_date,
        "by_domain": by_domain,
    }


@router.get("/sentiment")
async def mention_sentiment():
    """Sentiment distribution across mentions."""
    dist = await execute_query(
        "SELECT label, COUNT(*) as count FROM sentiment_scores GROUP BY label"
    )
    avg = await execute_query("SELECT AVG(score) as avg_score FROM sentiment_scores")
    by_source = await execute_query(
        """SELECT m.source_type, s.label, COUNT(*) as count
           FROM sentiment_scores s JOIN mentions m ON s.mention_id = m.id
           GROUP BY m.source_type, s.label"""
    )

    dist_map = {r["label"]: r["count"] for r in dist}
    avg_score = avg[0]["avg_score"] if avg and avg[0]["avg_score"] is not None else 0.0

    source_map: dict = {}
    for r in by_source:
        src = r["source_type"]
        if src not in source_map:
            source_map[src] = {}
        source_map[src][r["label"]] = r["count"]

    return {
        "positive": dist_map.get("positive", 0),
        "neutral": dist_map.get("neutral", 0),
        "negative": dist_map.get("negative", 0),
        "average_score": round(avg_score, 4),
        "by_source": source_map,
    }
