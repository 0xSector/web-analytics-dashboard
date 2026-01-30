from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CollectionRunOut(BaseModel):
    id: int
    started_at: str
    finished_at: Optional[str] = None
    status: str
    total_new_items: int
    error_message: Optional[str] = None


class MentionOut(BaseModel):
    id: int
    source_type: str
    url: str
    page_title: Optional[str] = None
    snippet: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[str] = None
    discovered_at: str
    metadata: dict[str, str] = {}
    sentiment: Optional[dict] = None


class MentionStats(BaseModel):
    total: int
    by_source: dict[str, int]
    by_date: list[dict]
    by_domain: list[dict]


class SentimentDistribution(BaseModel):
    positive: int
    neutral: int
    negative: int
    average_score: float
    by_source: dict[str, dict]


class BacklinkOut(BaseModel):
    id: int
    url: str
    page_title: Optional[str] = None
    snippet: Optional[str] = None
    discovered_at: str
    domain: str
    quality_score: Optional[int] = None
    category: Optional[str] = None


class BacklinkStats(BaseModel):
    total: int
    top_domains: list[dict]
    quality_distribution: dict[str, int]


class DashboardSummary(BaseModel):
    total_mentions: int
    new_this_week: int
    unique_referrers: int
    avg_sentiment: float
    mentions_over_time: list[dict]
    top_referrers: list[dict]
    source_breakdown: dict[str, int]
    recent_mentions: list[dict]
