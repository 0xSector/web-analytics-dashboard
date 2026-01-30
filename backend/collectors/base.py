from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional
import logging

logger = logging.getLogger(__name__)


@dataclass
class CollectedMention:
    source_type: str
    url: str
    page_title: Optional[str] = None
    snippet: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[str] = None
    metadata: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "source_type": self.source_type,
            "url": self.url,
            "page_title": self.page_title,
            "snippet": self.snippet,
            "author": self.author,
            "published_at": self.published_at,
            "metadata": self.metadata,
        }


class BaseCollector(ABC):
    """Abstract base for all data collectors."""

    name: str = "base"

    @abstractmethod
    async def collect(self) -> list[CollectedMention]:
        """Run the collection and return standardized mentions."""
        ...

    def log(self, msg: str) -> None:
        logger.info(f"[{self.name}] {msg}")

    def log_error(self, msg: str) -> None:
        logger.error(f"[{self.name}] {msg}")
