"""Relevance and recency filtering of scraped articles."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from .config import Config
from .models import Article

CAR_KEYWORDS = (
    "car",
    "cars",
    "suv",
    "sedan",
    "hatchback",
    "ev",
    "electric vehicle",
    "automobile",
    "automotive",
    "vehicle",
    "coupe",
    "crossover",
    "mpv",
    "facelift",
    "test drive",
    "auto expo",
)

MAX_AGE_WEEKS = 4


def _haystack(article: Article) -> str:
    return f"{article.title} {article.summary}".lower()


def _contains_keyword(text: str, keyword: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(keyword)}(?!\w)", text) is not None


def is_car_related(article: Article, config: Config | None = None) -> bool:
    """True when the article mentions a car keyword and no excluded keyword."""
    text = _haystack(article)
    excluded = config.exclude_keywords if config else []
    if any(_contains_keyword(text, keyword) for keyword in excluded):
        return False

    keywords = set(CAR_KEYWORDS)
    if config:
        keywords.update(config.keywords_boost)
    return any(_contains_keyword(text, keyword) for keyword in keywords)


def is_recent(
    article: Article,
    max_age: timedelta = timedelta(weeks=MAX_AGE_WEEKS),
    now: datetime | None = None,
) -> bool:
    """True when the article was published within ``max_age``.

    Articles without a publish date are dropped: keeping them would let stale
    items through the age filter indefinitely.
    """
    if article.published is None:
        return False
    now = now or datetime.now(timezone.utc)
    return now - article.published <= max_age


def filter_articles(
    articles: list[Article],
    config: Config | None = None,
    max_age: timedelta = timedelta(weeks=MAX_AGE_WEEKS),
    now: datetime | None = None,
) -> list[Article]:
    now = now or datetime.now(timezone.utc)
    return [
        article
        for article in articles
        if is_car_related(article, config) and is_recent(article, max_age, now)
    ]
