import asyncio
import random
import httpx
from bs4 import BeautifulSoup
from collectors.base import BaseCollector, CollectedMention
from config import TARGET_QUERY, REQUEST_TIMEOUT, MIN_DELAY, MAX_DELAY


class GoogleSearchCollector(BaseCollector):
    name = "google"

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }

    async def collect(self) -> list[CollectedMention]:
        mentions = await self._try_google()
        if not mentions:
            self.log("Google returned no results, trying DuckDuckGo fallback")
            mentions = await self._try_duckduckgo()
        return mentions

    async def _try_google(self) -> list[CollectedMention]:
        mentions: list[CollectedMention] = []
        try:
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, follow_redirects=True) as client:
                for start in range(0, 30, 10):
                    if start > 0:
                        await asyncio.sleep(random.uniform(MIN_DELAY, MAX_DELAY))
                    resp = await client.get(
                        "https://www.google.com/search",
                        params={"q": TARGET_QUERY, "start": str(start), "num": "10"},
                        headers=self.HEADERS,
                    )
                    if resp.status_code != 200:
                        self.log(f"Google returned {resp.status_code}")
                        break
                    mentions.extend(self._parse_google_html(resp.text))
        except Exception as e:
            self.log_error(f"Google search failed: {e}")
        return mentions

    def _parse_google_html(self, html: str) -> list[CollectedMention]:
        soup = BeautifulSoup(html, "lxml")
        results: list[CollectedMention] = []
        for div in soup.select("div.g"):
            link = div.select_one("a[href]")
            if not link or not link.get("href", "").startswith("http"):
                continue
            url = link["href"]
            title_el = div.select_one("h3")
            title = title_el.get_text(strip=True) if title_el else None
            snippet_el = div.select_one("div[data-sncf], div.VwiC3b, span.st")
            snippet = snippet_el.get_text(strip=True) if snippet_el else None
            results.append(CollectedMention(
                source_type="google",
                url=url,
                page_title=title,
                snippet=snippet,
            ))
        return results

    async def _try_duckduckgo(self) -> list[CollectedMention]:
        mentions: list[CollectedMention] = []
        try:
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, follow_redirects=True) as client:
                resp = await client.get(
                    "https://html.duckduckgo.com/html/",
                    params={"q": TARGET_QUERY},
                    headers=self.HEADERS,
                )
                if resp.status_code == 200:
                    mentions = self._parse_ddg_html(resp.text)
        except Exception as e:
            self.log_error(f"DuckDuckGo search failed: {e}")
        return mentions

    def _parse_ddg_html(self, html: str) -> list[CollectedMention]:
        soup = BeautifulSoup(html, "lxml")
        results: list[CollectedMention] = []
        for item in soup.select("div.result"):
            link = item.select_one("a.result__a")
            if not link:
                continue
            url = link.get("href", "")
            if not url.startswith("http"):
                continue
            title = link.get_text(strip=True)
            snippet_el = item.select_one("a.result__snippet")
            snippet = snippet_el.get_text(strip=True) if snippet_el else None
            results.append(CollectedMention(
                source_type="duckduckgo",
                url=url,
                page_title=title,
                snippet=snippet,
            ))
        return results
