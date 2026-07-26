"""Loading and validation of the ``website.json`` configuration file."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_CONFIG_PATH = Path("website.json")
DEFAULT_DATE_RANGE_DAYS = 28


@dataclass(frozen=True)
class Website:
    name: str
    url: str
    type: str = "listing"
    rss_url: str | None = None
    selectors: dict[str, str] = field(default_factory=dict)

    @property
    def feed_url(self) -> str:
        return self.rss_url or self.url


@dataclass(frozen=True)
class Config:
    websites: list[Website]
    date_range_days: int = DEFAULT_DATE_RANGE_DAYS
    keywords_boost: list[str] = field(default_factory=list)
    exclude_keywords: list[str] = field(default_factory=list)


def parse_config(raw: dict) -> Config:
    if not isinstance(raw, dict):
        raise ValueError("configuration root must be a JSON object")

    websites = []
    for entry in raw.get("websites", []):
        url = entry.get("url")
        if not url:
            raise ValueError(f"website entry {entry!r} is missing 'url'")
        websites.append(
            Website(
                name=entry.get("name") or url,
                url=url,
                type=(entry.get("type") or "listing").lower(),
                rss_url=entry.get("rss_url"),
                selectors=entry.get("selectors") or {},
            )
        )
    if not websites:
        raise ValueError("configuration must define at least one website")

    days = raw.get("date_range_days", DEFAULT_DATE_RANGE_DAYS)
    if not isinstance(days, int) or days <= 0:
        raise ValueError("'date_range_days' must be a positive integer")

    return Config(
        websites=websites,
        date_range_days=days,
        keywords_boost=[k.lower() for k in raw.get("keywords_boost", [])],
        exclude_keywords=[k.lower() for k in raw.get("exclude_keywords", [])],
    )


def load_config(path: Path | str = DEFAULT_CONFIG_PATH) -> Config:
    with Path(path).open(encoding="utf-8") as handle:
        return parse_config(json.load(handle))
