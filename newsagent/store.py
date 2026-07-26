"""Persistence of already-read URLs and of the extracted article output."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .models import Article

DEFAULT_SEEN_PATH = Path("seen_urls.json")
DEFAULT_OUTPUT_PATH = Path("articles.json")


class SeenStore:
    """Tracks URLs that have already been processed in previous runs."""

    def __init__(self, path: Path | str = DEFAULT_SEEN_PATH):
        self.path = Path(path)
        self._urls: set[str] = self._load()

    def _load(self) -> set[str]:
        if not self.path.exists():
            return set()
        try:
            with self.path.open(encoding="utf-8") as handle:
                data = json.load(handle)
        except (json.JSONDecodeError, OSError):
            return set()
        if isinstance(data, dict):
            data = data.get("urls", [])
        return {url for url in data if isinstance(url, str)}

    def __contains__(self, url: str) -> bool:
        return url in self._urls

    def __len__(self) -> int:
        return len(self._urls)

    @property
    def urls(self) -> set[str]:
        return set(self._urls)

    def add(self, url: str) -> None:
        self._urls.add(url)

    def filter_unseen(self, articles: list[Article]) -> list[Article]:
        """Drop articles already recorded, and duplicates within this batch."""
        unseen: list[Article] = []
        batch: set[str] = set()
        for article in articles:
            if article.url in self._urls or article.url in batch:
                continue
            batch.add(article.url)
            unseen.append(article)
        return unseen

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "urls": sorted(self._urls),
        }
        with self.path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)


def save_articles(articles: list[Article], path: Path | str = DEFAULT_OUTPUT_PATH) -> Path:
    """Write articles to ``path``, merging with any previously saved ones."""
    path = Path(path)
    existing: list[dict] = []
    if path.exists():
        try:
            with path.open(encoding="utf-8") as handle:
                data = json.load(handle)
            existing = data.get("articles", []) if isinstance(data, dict) else data
        except (json.JSONDecodeError, OSError):
            existing = []

    known = {item.get("url") for item in existing}
    merged = existing + [a.to_dict() for a in articles if a.url not in known]

    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(merged),
        "articles": merged,
    }
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
    return path
