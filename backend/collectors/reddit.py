import asyncio
import httpx
from collectors.base import BaseCollector, CollectedMention
from config import TARGET_DOMAIN, REQUEST_TIMEOUT


class RedditCollector(BaseCollector):
    name = "reddit"

    HEADERS = {
        "User-Agent": "WebAnalyticsDashboard/1.0 (research project)",
        "Accept": "application/json",
    }

    async def collect(self) -> list[CollectedMention]:
        mentions: list[CollectedMention] = []
        after = None
        try:
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, follow_redirects=True) as client:
                for _ in range(5):  # max 5 pages
                    params: dict = {"q": TARGET_DOMAIN, "limit": "25", "sort": "new"}
                    if after:
                        params["after"] = after
                    resp = await client.get(
                        "https://www.reddit.com/search.json",
                        params=params,
                        headers=self.HEADERS,
                    )
                    if resp.status_code != 200:
                        self.log(f"Reddit returned {resp.status_code}")
                        break
                    data = resp.json()
                    children = data.get("data", {}).get("children", [])
                    if not children:
                        break
                    for child in children:
                        post = child.get("data", {})
                        mention = self._parse_post(post)
                        if mention:
                            mentions.append(mention)
                    after = data.get("data", {}).get("after")
                    if not after:
                        break
                    await asyncio.sleep(2)
        except Exception as e:
            self.log_error(f"Reddit collection failed: {e}")
        self.log(f"Collected {len(mentions)} Reddit mentions")
        return mentions

    def _parse_post(self, post: dict) -> CollectedMention | None:
        permalink = post.get("permalink", "")
        if not permalink:
            return None
        url = f"https://www.reddit.com{permalink}"
        title = post.get("title", "")
        selftext = post.get("selftext", "")
        snippet = selftext[:300] if selftext else title
        created_utc = post.get("created_utc")
        published_at = None
        if created_utc:
            from datetime import datetime, timezone
            published_at = datetime.fromtimestamp(created_utc, tz=timezone.utc).isoformat()
        return CollectedMention(
            source_type="reddit",
            url=url,
            page_title=title,
            snippet=snippet,
            author=post.get("author"),
            published_at=published_at,
            metadata={
                "subreddit": post.get("subreddit", ""),
                "score": str(post.get("score", 0)),
                "num_comments": str(post.get("num_comments", 0)),
                "upvote_ratio": str(post.get("upvote_ratio", 0)),
            },
        )
