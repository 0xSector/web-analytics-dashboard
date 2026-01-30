import httpx
from bs4 import BeautifulSoup
from collectors.base import BaseCollector, CollectedMention
from config import TARGET_DOMAIN, REQUEST_TIMEOUT


NITTER_INSTANCES = [
    "https://nitter.privacydev.net",
    "https://nitter.poast.org",
    "https://nitter.woodland.cafe",
    "https://nitter.1d4.us",
    "https://nitter.kavin.rocks",
]


class TwitterCollector(BaseCollector):
    name = "twitter"

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html",
    }

    async def collect(self) -> list[CollectedMention]:
        for instance in NITTER_INSTANCES:
            self.log(f"Trying {instance}")
            mentions = await self._try_instance(instance)
            if mentions:
                return mentions
        self.log("All Nitter instances failed")
        return []

    async def _try_instance(self, base_url: str) -> list[CollectedMention]:
        try:
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, follow_redirects=True) as client:
                resp = await client.get(
                    f"{base_url}/search",
                    params={"f": "tweets", "q": TARGET_DOMAIN},
                    headers=self.HEADERS,
                )
                if resp.status_code != 200:
                    self.log(f"{base_url} returned {resp.status_code}")
                    return []
                return self._parse_nitter_html(resp.text, base_url)
        except Exception as e:
            self.log_error(f"{base_url} failed: {e}")
            return []

    def _parse_nitter_html(self, html: str, base_url: str) -> list[CollectedMention]:
        soup = BeautifulSoup(html, "lxml")
        results: list[CollectedMention] = []
        for item in soup.select(".timeline-item"):
            content_el = item.select_one(".tweet-content")
            if not content_el:
                continue
            text = content_el.get_text(strip=True)
            link_el = item.select_one(".tweet-link")
            tweet_path = link_el.get("href", "") if link_el else ""
            if not tweet_path:
                continue
            url = f"https://twitter.com{tweet_path}" if tweet_path.startswith("/") else tweet_path
            username_el = item.select_one(".username")
            author = username_el.get_text(strip=True) if username_el else None
            date_el = item.select_one(".tweet-date a")
            published_at = date_el.get("title") if date_el else None

            stats = {}
            for stat in item.select(".tweet-stat"):
                icon = stat.select_one(".icon-container")
                val = stat.get_text(strip=True)
                if icon:
                    classes = icon.get("class", [])
                    class_str = " ".join(classes) if isinstance(classes, list) else classes
                    if "comment" in class_str or "reply" in class_str:
                        stats["replies"] = val
                    elif "retweet" in class_str:
                        stats["retweets"] = val
                    elif "heart" in class_str or "like" in class_str:
                        stats["likes"] = val

            results.append(CollectedMention(
                source_type="twitter",
                url=url,
                page_title=None,
                snippet=text[:300],
                author=author,
                published_at=published_at,
                metadata=stats,
            ))
        self.log(f"Parsed {len(results)} tweets from {base_url}")
        return results
