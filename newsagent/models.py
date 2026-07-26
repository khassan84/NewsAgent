"""Article data model shared across the pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Article:
    url: str
    title: str
    summary: str = ""
    published: datetime | None = None
    source: str = ""

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "title": self.title,
            "summary": self.summary,
            "published": self.published.isoformat() if self.published else None,
            "source": self.source,
        }
