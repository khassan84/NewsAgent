"""Fetching articles from RSS feeds and HTML listing pages."""

from __future__ import annotations

import logging
from urllib.parse import urljoin

import feedparser
import requests
from bs4 import BeautifulSoup

from .config import Website
from .dates import from_struct_time, parse_date
from .models import Article

logger = logging.getLogger(__name__)

USER_AGENT = "NewsAgent/1.0 (+https://github.com/khassan84/NewsAgent)"
REQUEST_TIMEOUT = 20

DEFAULT_SELECTORS = {
    "article": "article",
    "title": "h2, h3",
    "link": "a",
    "date": "time",
    "summary": "p",
}


def fetch_html(url: str, session: requests.Session | None = None) -> str:
    client = session or requests
    response = client.get(url, headers={"User-Agent": USER_AGENT}, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.text


def _text(node) -> str:
    return node.get_text(" ", strip=True) if node else ""


def parse_listing(html: str, website: Website) -> list[Article]:
    selectors = {**DEFAULT_SELECTORS, **website.selectors}
    soup = BeautifulSoup(html, "html.parser")

    articles: list[Article] = []
    for node in soup.select(selectors["article"]):
        link_node = node.select_one(selectors["link"])
        href = link_node.get("href") if link_node else None
        if not href:
            continue

        title_node = node.select_one(selectors["title"])
        date_node = node.select_one(selectors["date"])
        published = None
        if date_node:
            published = parse_date(date_node.get("datetime") or _text(date_node))

        articles.append(
            Article(
                url=urljoin(website.url, href),
                title=_text(title_node) or _text(link_node),
                summary=_text(node.select_one(selectors["summary"])),
                published=published,
                source=website.name,
            )
        )
    return articles


def parse_feed(content: str, website: Website) -> list[Article]:
    feed = feedparser.parse(content)
    articles: list[Article] = []
    for entry in feed.entries:
        link = entry.get("link")
        if not link:
            continue
        published = from_struct_time(
            entry.get("published_parsed") or entry.get("updated_parsed")
        ) or parse_date(entry.get("published") or entry.get("updated"))
        articles.append(
            Article(
                url=link,
                title=entry.get("title", ""),
                summary=BeautifulSoup(entry.get("summary", ""), "html.parser").get_text(
                    " ", strip=True
                ),
                published=published,
                source=website.name,
            )
        )
    return articles


def fetch_website(website: Website, session: requests.Session | None = None) -> list[Article]:
    """Fetch and parse a single website, returning an empty list on failure."""
    try:
        content = fetch_html(website.feed_url, session=session)
    except requests.RequestException as exc:
        logger.warning("failed to fetch %s: %s", website.feed_url, exc)
        return []

    if website.type == "rss":
        return parse_feed(content, website)
    return parse_listing(content, website)
