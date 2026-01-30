from fastapi import APIRouter, Query
from typing import Optional
from database.db import execute_query

router = APIRouter(prefix="/api/backlinks", tags=["backlinks"])


@router.get("")
async def list_backlinks(
    sort_by: str = Query("discovered_at", pattern="^(discovered_at|url|quality_score)$"),
    sort_dir: str = Query("desc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    min_quality: Optional[int] = None,
):
    """List backlink mentions with domain quality scores."""
    conditions = ["m.source_type IN ('commoncrawl', 'wayback', 'google', 'duckduckgo')"]
    params: list = []

    if min_quality is not None:
        conditions.append("COALESCE(d.quality_score, 0) >= ?")
        params.append(min_quality)

    where = f"WHERE {' AND '.join(conditions)}"
    offset = (page - 1) * page_size

    # Use the domain extraction in SQL for joining
    order_col = f"d.{sort_by}" if sort_by == "quality_score" else f"m.{sort_by}"

    count_rows = await execute_query(
        f"""SELECT COUNT(*) as total FROM mentions m
            LEFT JOIN domain_scores d ON d.domain = (
              CASE
                WHEN INSTR(REPLACE(REPLACE(m.url, 'https://', ''), 'http://', ''), '/') > 0
                THEN SUBSTR(REPLACE(REPLACE(m.url, 'https://', ''), 'http://', ''), 1,
                     INSTR(REPLACE(REPLACE(m.url, 'https://', ''), 'http://', ''), '/') - 1)
                ELSE REPLACE(REPLACE(m.url, 'https://', ''), 'http://', '')
              END
            )
            {where}""",
        tuple(params),
    )
    total = count_rows[0]["total"] if count_rows else 0

    rows = await execute_query(
        f"""SELECT m.id, m.url, m.page_title, m.snippet, m.discovered_at, m.source_type,
                   (CASE
                     WHEN INSTR(REPLACE(REPLACE(m.url, 'https://', ''), 'http://', ''), '/') > 0
                     THEN SUBSTR(REPLACE(REPLACE(m.url, 'https://', ''), 'http://', ''), 1,
                          INSTR(REPLACE(REPLACE(m.url, 'https://', ''), 'http://', ''), '/') - 1)
                     ELSE REPLACE(REPLACE(m.url, 'https://', ''), 'http://', '')
                   END) as domain,
                   d.quality_score, d.category
            FROM mentions m
            LEFT JOIN domain_scores d ON d.domain = (
              CASE
                WHEN INSTR(REPLACE(REPLACE(m.url, 'https://', ''), 'http://', ''), '/') > 0
                THEN SUBSTR(REPLACE(REPLACE(m.url, 'https://', ''), 'http://', ''), 1,
                     INSTR(REPLACE(REPLACE(m.url, 'https://', ''), 'http://', ''), '/') - 1)
                ELSE REPLACE(REPLACE(m.url, 'https://', ''), 'http://', '')
              END
            )
            {where}
            ORDER BY {order_col} {sort_dir}
            LIMIT ? OFFSET ?""",
        tuple(params) + (page_size, offset),
    )

    return {"items": rows, "total": total, "page": page, "page_size": page_size}


@router.get("/stats")
async def backlink_stats():
    """Top referring domains and quality distribution."""
    top_domains = await execute_query(
        """SELECT
             (CASE
               WHEN INSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), '/') > 0
               THEN SUBSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), 1,
                    INSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), '/') - 1)
               ELSE REPLACE(REPLACE(url, 'https://', ''), 'http://', '')
             END) as domain,
             COUNT(*) as count
           FROM mentions
           WHERE source_type IN ('commoncrawl', 'wayback', 'google', 'duckduckgo')
           GROUP BY domain ORDER BY count DESC LIMIT 20"""
    )

    quality_dist = await execute_query(
        """SELECT
             CASE
               WHEN quality_score >= 70 THEN 'high'
               WHEN quality_score >= 40 THEN 'medium'
               ELSE 'low'
             END as tier,
             COUNT(*) as count
           FROM domain_scores
           GROUP BY tier"""
    )

    total_rows = await execute_query(
        "SELECT COUNT(*) as total FROM mentions WHERE source_type IN ('commoncrawl', 'wayback', 'google', 'duckduckgo')"
    )
    total = total_rows[0]["total"] if total_rows else 0

    return {
        "total": total,
        "top_domains": top_domains,
        "quality_distribution": {r["tier"]: r["count"] for r in quality_dist},
    }
