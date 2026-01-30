import asyncio
import logging
from collectors.base import BaseCollector, CollectedMention
from collectors.google_search import GoogleSearchCollector
from collectors.reddit import RedditCollector
from collectors.twitter import TwitterCollector
from collectors.backlinks import BacklinkCollector

logger = logging.getLogger(__name__)

ALL_COLLECTORS: list[type[BaseCollector]] = [
    GoogleSearchCollector,
    RedditCollector,
    TwitterCollector,
    BacklinkCollector,
]


async def run_all_collectors() -> list[CollectedMention]:
    """Run all registered collectors concurrently and return combined results."""
    tasks = [cls().collect() for cls in ALL_COLLECTORS]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_mentions: list[CollectedMention] = []
    for i, result in enumerate(results):
        name = ALL_COLLECTORS[i].name
        if isinstance(result, Exception):
            logger.error(f"Collector {name} failed: {result}")
            continue
        logger.info(f"Collector {name} returned {len(result)} mentions")
        all_mentions.extend(result)

    # Deduplicate by URL
    seen_urls: set[str] = set()
    unique: list[CollectedMention] = []
    for m in all_mentions:
        if m.url not in seen_urls:
            seen_urls.add(m.url)
            unique.append(m)

    logger.info(f"Total unique mentions: {len(unique)}")
    return unique
