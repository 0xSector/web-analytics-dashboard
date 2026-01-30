import asyncio
import json
import httpx
from urllib.parse import urlparse
from collectors.base import BaseCollector, CollectedMention
from config import TARGET_DOMAIN, REQUEST_TIMEOUT

# How many historical CommonCrawl indexes to query (most recent first).
CC_MAX_INDEXES = 12


class BacklinkCollector(BaseCollector):
    name = "backlinks"

    async def collect(self) -> list[CollectedMention]:
        mentions: list[CollectedMention] = []
        cc_mentions = await self._common_crawl()
        mentions.extend(cc_mentions)
        wb_mentions = await self._wayback_machine()
        mentions.extend(wb_mentions)
        self.log(f"Collected {len(mentions)} backlinks total")
        return mentions

    async def _common_crawl(self) -> list[CollectedMention]:
        """Query multiple historical CommonCrawl CDX indexes."""
        all_results: list[CollectedMention] = []
        try:
            async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
                idx_resp = await client.get("https://index.commoncrawl.org/collinfo.json")
                if idx_resp.status_code != 200:
                    self.log("Could not fetch CommonCrawl index list")
                    return all_results
                indexes = idx_resp.json()
                if not indexes:
                    return all_results

                # Take up to CC_MAX_INDEXES most-recent indexes
                targets = indexes[:CC_MAX_INDEXES]
                self.log(f"Querying {len(targets)} CommonCrawl indexes")

                for idx_info in targets:
                    cdx_api = idx_info.get("cdx-api")
                    idx_id = idx_info.get("id", "unknown")
                    if not cdx_api:
                        continue
                    results = await self._query_cc_index(client, cdx_api, idx_id)
                    all_results.extend(results)
                    # Small delay to be polite to the API
                    await asyncio.sleep(1)

        except Exception as e:
            self.log_error(f"CommonCrawl failed: {e}")
        self.log(f"CommonCrawl returned {len(all_results)} results across indexes")
        return all_results

    async def _query_cc_index(
        self, client: httpx.AsyncClient, cdx_api: str, idx_id: str
    ) -> list[CollectedMention]:
        """Query a single CommonCrawl CDX index."""
        results: list[CollectedMention] = []
        try:
            resp = await client.get(
                cdx_api,
                params={
                    "url": f"*.{TARGET_DOMAIN}",
                    "output": "json",
                    "limit": "200",
                },
            )
            if resp.status_code != 200:
                self.log(f"CommonCrawl index {idx_id} returned {resp.status_code}")
                return results

            for line in resp.text.strip().split("\n"):
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                    url = record.get("url", "")
                    if not url:
                        continue
                    timestamp = record.get("timestamp", "")
                    published_at = None
                    if len(timestamp) >= 8:
                        published_at = f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"
                    results.append(CollectedMention(
                        source_type="commoncrawl",
                        url=url,
                        page_title=None,
                        snippet=None,
                        published_at=published_at,
                        metadata={
                            "cc_index": idx_id,
                            "timestamp": timestamp,
                            "status": record.get("status", ""),
                            "mime": record.get("mime", ""),
                        },
                    ))
                except Exception:
                    continue
            self.log(f"Index {idx_id}: {len(results)} results")
        except Exception as e:
            self.log_error(f"CommonCrawl index {idx_id} failed: {e}")
        return results

    async def _wayback_machine(self) -> list[CollectedMention]:
        """Query Wayback Machine CDX API for archived snapshots."""
        results: list[CollectedMention] = []
        try:
            async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
                resp = await client.get(
                    "https://web.archive.org/cdx/search/cdx",
                    params={
                        "url": f"{TARGET_DOMAIN}/*",
                        "output": "json",
                        "limit": "1000",
                        "fl": "original,timestamp,statuscode,mimetype",
                        "collapse": "urlkey",  # deduplicate by URL
                    },
                )
                if resp.status_code != 200:
                    self.log(f"Wayback Machine returned {resp.status_code}")
                    return results

                rows = resp.json()
                if len(rows) < 2:
                    return results

                headers = rows[0]
                for row in rows[1:]:
                    record = dict(zip(headers, row))
                    url = record.get("original", "")
                    if not url:
                        continue
                    timestamp = record.get("timestamp", "")
                    published_at = None
                    if len(timestamp) >= 8:
                        published_at = f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"
                    results.append(CollectedMention(
                        source_type="wayback",
                        url=url,
                        page_title=None,
                        snippet=None,
                        published_at=published_at,
                        metadata={
                            "timestamp": timestamp,
                            "statuscode": record.get("statuscode", ""),
                            "mimetype": record.get("mimetype", ""),
                        },
                    ))
        except Exception as e:
            self.log_error(f"Wayback Machine failed: {e}")
        self.log(f"Wayback Machine returned {len(results)} results")
        return results
