"""End-to-end pipeline: config -> fetch -> filter -> dedupe -> save."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from .config import Config, load_config
from .fetchers import fetch_website
from .filters import MAX_AGE_WEEKS, filter_articles
from .models import Article
from .store import DEFAULT_OUTPUT_PATH, DEFAULT_SEEN_PATH, SeenStore, save_articles

logger = logging.getLogger(__name__)


@dataclass
class RunResult:
    fetched: int
    kept: int
    new: int
    articles: list[Article]
    output_path: Path


def collect_articles(config: Config, session: requests.Session | None = None) -> list[Article]:
    articles: list[Article] = []
    for website in config.websites:
        found = fetch_website(website, session=session)
        logger.info("%s: %d articles", website.name, len(found))
        articles.extend(found)
    return articles


def run(
    config_path: Path | str = "website.json",
    output_path: Path | str = DEFAULT_OUTPUT_PATH,
    seen_path: Path | str = DEFAULT_SEEN_PATH,
    max_age_weeks: int = MAX_AGE_WEEKS,
    session: requests.Session | None = None,
    now: datetime | None = None,
) -> RunResult:
    config = load_config(config_path)
    seen = SeenStore(seen_path)

    fetched = collect_articles(config, session=session)
    unseen = seen.filter_unseen(fetched)
    kept = filter_articles(
        unseen,
        config,
        max_age=timedelta(weeks=max_age_weeks),
        now=now or datetime.now(timezone.utc),
    )

    # Every fetched URL is marked as read, including the ones filtered out, so
    # that later runs do not re-evaluate them.
    for article in fetched:
        seen.add(article.url)
    seen.save()

    path = save_articles(kept, output_path)
    return RunResult(
        fetched=len(fetched),
        kept=len(kept),
        new=len(kept),
        articles=kept,
        output_path=path,
    )
