from fastapi import APIRouter
from database.db import execute_query

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary")
async def dashboard_summary():
    """All dashboard widget data in one call."""
    # Total mentions
    total_rows = await execute_query("SELECT COUNT(*) as total FROM mentions")
    total_mentions = total_rows[0]["total"] if total_rows else 0

    # New this week
    new_week = await execute_query(
        "SELECT COUNT(*) as count FROM mentions WHERE discovered_at >= datetime('now', '-7 days')"
    )
    new_this_week = new_week[0]["count"] if new_week else 0

    # Unique referrers (unique domains)
    referrers = await execute_query(
        """SELECT COUNT(DISTINCT
             CASE
               WHEN INSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), '/') > 0
               THEN SUBSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), 1,
                    INSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), '/') - 1)
               ELSE REPLACE(REPLACE(url, 'https://', ''), 'http://', '')
             END
           ) as count FROM mentions"""
    )
    unique_referrers = referrers[0]["count"] if referrers else 0

    # Average sentiment
    avg_sent = await execute_query("SELECT AVG(score) as avg FROM sentiment_scores")
    avg_sentiment = round(avg_sent[0]["avg"], 4) if avg_sent and avg_sent[0]["avg"] is not None else 0.0

    # Mentions over time (last 30 days)
    mentions_over_time = await execute_query(
        """SELECT date(discovered_at) as date, COUNT(*) as count
           FROM mentions
           WHERE discovered_at >= datetime('now', '-30 days')
           GROUP BY date(discovered_at) ORDER BY date"""
    )

    # Top referrers
    top_referrers = await execute_query(
        """SELECT
             (CASE
               WHEN INSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), '/') > 0
               THEN SUBSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), 1,
                    INSTR(REPLACE(REPLACE(url, 'https://', ''), 'http://', ''), '/') - 1)
               ELSE REPLACE(REPLACE(url, 'https://', ''), 'http://', '')
             END) as domain,
             COUNT(*) as count
           FROM mentions
           GROUP BY domain ORDER BY count DESC LIMIT 10"""
    )

    # Source breakdown
    source_rows = await execute_query(
        "SELECT source_type, COUNT(*) as count FROM mentions GROUP BY source_type"
    )
    source_breakdown = {r["source_type"]: r["count"] for r in source_rows}

    # Recent mentions
    recent = await execute_query(
        """SELECT m.id, m.source_type, m.url, m.page_title, m.snippet, m.author,
                  m.discovered_at, s.score as sentiment_score, s.label as sentiment_label
           FROM mentions m
           LEFT JOIN sentiment_scores s ON m.id = s.mention_id
           ORDER BY m.discovered_at DESC LIMIT 10"""
    )

    return {
        "total_mentions": total_mentions,
        "new_this_week": new_this_week,
        "unique_referrers": unique_referrers,
        "avg_sentiment": avg_sentiment,
        "mentions_over_time": mentions_over_time,
        "top_referrers": top_referrers,
        "source_breakdown": source_breakdown,
        "recent_mentions": recent,
    }
