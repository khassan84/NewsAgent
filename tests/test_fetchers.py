from datetime import datetime, timezone

import pytest
import requests

from newsagent.config import Website
from newsagent.fetchers import fetch_website, parse_feed, parse_listing

LISTING_HTML = """
<html><body>
  <div class="news-item">
    <h2><a href="/news/new-suv">New SUV launched</a></h2>
    <span class="date">2026-07-20</span>
    <p class="summary">A brand new SUV.</p>
  </div>
  <div class="news-item">
    <h2><a href="https://other.test/news/ev">EV price cut</a></h2>
    <span class="date">not a date</span>
    <p class="summary">Cheaper EVs.</p>
  </div>
  <div class="news-item"><h2>No link here</h2></div>
</body></html>
"""

RSS_XML = """<?xml version="1.0"?>
<rss version="2.0"><channel>
  <item>
    <title>Sedan review</title>
    <link>https://feed.test/sedan</link>
    <description>&lt;p&gt;Great &lt;b&gt;sedan&lt;/b&gt;&lt;/p&gt;</description>
    <pubDate>Mon, 20 Jul 2026 10:00:00 GMT</pubDate>
  </item>
  <item><title>No link</title></item>
</channel></rss>
"""

LISTING_SITE = Website(
    name="CarDekho",
    url="https://cars.test/news",
    type="listing",
    selectors={
        "article": ".news-item",
        "title": "h2 a",
        "link": "h2 a",
        "date": ".date",
        "summary": ".summary",
    },
)
RSS_SITE = Website(
    name="Feed", url="https://feed.test", type="rss", rss_url="https://feed.test/rss"
)


def test_parse_listing_extracts_fields_and_resolves_relative_urls():
    articles = parse_listing(LISTING_HTML, LISTING_SITE)
    assert len(articles) == 2
    first = articles[0]
    assert first.url == "https://cars.test/news/new-suv"
    assert first.title == "New SUV launched"
    assert first.summary == "A brand new SUV."
    assert first.published == datetime(2026, 7, 20, tzinfo=timezone.utc)
    assert first.source == "CarDekho"


def test_parse_listing_keeps_absolute_urls_and_tolerates_bad_dates():
    second = parse_listing(LISTING_HTML, LISTING_SITE)[1]
    assert second.url == "https://other.test/news/ev"
    assert second.published is None


def test_parse_listing_falls_back_to_default_selectors():
    html = "<article><h2><a href='/a'>Car news</a></h2><p>Summary</p></article>"
    articles = parse_listing(html, Website(name="D", url="https://d.test"))
    assert articles[0].url == "https://d.test/a"
    assert articles[0].title == "Car news"


def test_parse_feed_extracts_entries_and_strips_html():
    articles = parse_feed(RSS_XML, RSS_SITE)
    assert len(articles) == 1
    assert articles[0].url == "https://feed.test/sedan"
    assert articles[0].summary == "Great sedan"
    assert articles[0].published == datetime(2026, 7, 20, 10, 0, tzinfo=timezone.utc)


class _Response:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        return None


class _Session:
    def __init__(self, text):
        self.text = text
        self.requested: list[str] = []

    def get(self, url, **_kwargs):
        self.requested.append(url)
        return _Response(self.text)


class _FailingSession:
    def get(self, url, **_kwargs):
        raise requests.ConnectionError("boom")


def test_fetch_website_uses_feed_url_for_rss():
    session = _Session(RSS_XML)
    articles = fetch_website(RSS_SITE, session=session)
    assert session.requested == ["https://feed.test/rss"]
    assert articles[0].title == "Sedan review"


def test_fetch_website_parses_listing_pages():
    session = _Session(LISTING_HTML)
    assert len(fetch_website(LISTING_SITE, session=session)) == 2


def test_fetch_website_returns_empty_list_on_network_error(caplog):
    with caplog.at_level("WARNING"):
        assert fetch_website(LISTING_SITE, session=_FailingSession()) == []
    assert "failed to fetch" in caplog.text


@pytest.mark.parametrize("html", ["", "<html></html>"])
def test_parse_listing_handles_empty_documents(html):
    assert parse_listing(html, LISTING_SITE) == []
