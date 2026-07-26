from datetime import datetime, timedelta, timezone

from newsagent.config import parse_config
from newsagent.filters import filter_articles, is_car_related, is_recent
from newsagent.models import Article

NOW = datetime(2026, 7, 26, tzinfo=timezone.utc)


def article(title="", summary="", published=NOW):
    return Article(url="https://a.test/1", title=title, summary=summary, published=published)


def test_car_keyword_in_title():
    assert is_car_related(article(title="New SUV launched"))


def test_car_keyword_in_summary():
    assert is_car_related(article(summary="The electric vehicle goes on sale"))


def test_non_car_article_rejected():
    assert not is_car_related(article(title="Stock market rallies"))


def test_substring_match_does_not_count():
    assert not is_car_related(article(title="Carbon emissions report"))


def test_exclude_keywords_win_over_car_keywords():
    config = parse_config({"websites": [{"url": "https://a.test"}], "exclude_keywords": ["bike"]})
    assert not is_car_related(article(title="Car vs bike comparison"), config)


def test_boost_keywords_extend_vocabulary():
    config = parse_config({"websites": [{"url": "https://a.test"}], "keywords_boost": ["maruti"]})
    piece = article(title="Maruti announces new plant")
    assert is_car_related(piece, config)
    assert not is_car_related(piece)


def test_recent_within_four_weeks():
    assert is_recent(article(published=NOW - timedelta(days=27)), now=NOW)


def test_older_than_four_weeks_rejected():
    assert not is_recent(article(published=NOW - timedelta(days=29)), now=NOW)


def test_missing_publish_date_rejected():
    assert not is_recent(article(published=None), now=NOW)


def test_filter_articles_applies_both_rules():
    articles = [
        article(title="New car launched", published=NOW - timedelta(days=1)),
        article(title="New car launched", published=NOW - timedelta(days=60)),
        article(title="Cricket final", published=NOW),
    ]
    kept = filter_articles(articles, max_age=timedelta(weeks=4), now=NOW)
    assert [a.published for a in kept] == [NOW - timedelta(days=1)]
