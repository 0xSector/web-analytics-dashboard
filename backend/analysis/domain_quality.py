import logging
from urllib.parse import urlparse
from database.db import get_connection

logger = logging.getLogger(__name__)

# Heuristic domain quality tiers
HIGH_QUALITY_DOMAINS = {
    "github.com", "medium.com", "dev.to", "reddit.com", "twitter.com",
    "x.com", "youtube.com", "linkedin.com", "stackoverflow.com",
    "news.ycombinator.com", "coindesk.com", "cointelegraph.com",
    "decrypt.co", "theblock.co", "bloomberg.com", "reuters.com",
    "forbes.com", "techcrunch.com", "theverge.com", "arstechnica.com",
    "bbc.com", "nytimes.com", "wsj.com",
}

MEDIUM_QUALITY_PATTERNS = {
    ".edu", ".gov", ".org",
}

CATEGORY_MAP = {
    "github.com": "code",
    "medium.com": "blog",
    "dev.to": "blog",
    "reddit.com": "social",
    "twitter.com": "social",
    "x.com": "social",
    "youtube.com": "video",
    "linkedin.com": "social",
    "stackoverflow.com": "qa",
    "news.ycombinator.com": "social",
    "coindesk.com": "crypto-news",
    "cointelegraph.com": "crypto-news",
    "decrypt.co": "crypto-news",
    "theblock.co": "crypto-news",
}


def score_domain(domain: str) -> dict:
    """Return {'quality_score': int, 'category': str} for a domain."""
    domain = domain.lower().strip()

    if domain in HIGH_QUALITY_DOMAINS:
        category = CATEGORY_MAP.get(domain, "news")
        return {"quality_score": 80, "category": category}

    for pattern in MEDIUM_QUALITY_PATTERNS:
        if domain.endswith(pattern):
            return {"quality_score": 60, "category": "institutional"}

    # Check if it's a known platform subdomain
    for known in HIGH_QUALITY_DOMAINS:
        if domain.endswith(f".{known}"):
            category = CATEGORY_MAP.get(known, "platform")
            return {"quality_score": 70, "category": category}

    # Default: low-medium score for unknown domains
    return {"quality_score": 30, "category": "other"}


async def score_unscored_domains() -> int:
    """Score all domains from backlink mentions that aren't scored yet."""
    conn = await get_connection()
    count = 0
    try:
        cursor = await conn.execute("""
            SELECT DISTINCT url FROM mentions
            WHERE source_type IN ('commoncrawl', 'wayback', 'google', 'duckduckgo')
        """)
        rows = await cursor.fetchall()
        domains_seen: set[str] = set()
        for row in rows:
            try:
                domain = urlparse(row["url"]).netloc.lower()
                if not domain or domain in domains_seen:
                    continue
                domains_seen.add(domain)
                result = score_domain(domain)
                await conn.execute(
                    """INSERT OR REPLACE INTO domain_scores (domain, quality_score, category, updated_at)
                       VALUES (?, ?, ?, datetime('now'))""",
                    (domain, result["quality_score"], result["category"]),
                )
                count += 1
            except Exception:
                continue
        await conn.commit()
    except Exception as e:
        logger.error(f"Domain scoring failed: {e}")
    finally:
        await conn.close()
    logger.info(f"Scored {count} domains")
    return count
