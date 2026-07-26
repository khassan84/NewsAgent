import json
from datetime import datetime, timezone

from newsagent.models import Article
from newsagent.store import SeenStore, save_articles


def article(url, title="Car news"):
    return Article(
        url=url,
        title=title,
        summary="s",
        published=datetime(2026, 7, 20, tzinfo=timezone.utc),
        source="src",
    )


def test_seen_store_starts_empty_when_file_missing(tmp_path):
    store = SeenStore(tmp_path / "seen.json")
    assert len(store) == 0
    assert "https://a.test/1" not in store


def test_seen_store_roundtrip(tmp_path):
    path = tmp_path / "seen.json"
    store = SeenStore(path)
    store.add("https://a.test/1")
    store.save()

    reloaded = SeenStore(path)
    assert "https://a.test/1" in reloaded
    assert json.loads(path.read_text())["urls"] == ["https://a.test/1"]


def test_seen_store_reads_plain_list_format(tmp_path):
    path = tmp_path / "seen.json"
    path.write_text(json.dumps(["https://a.test/1", 5]))
    assert SeenStore(path).urls == {"https://a.test/1"}


def test_seen_store_tolerates_corrupt_file(tmp_path):
    path = tmp_path / "seen.json"
    path.write_text("{not json")
    assert len(SeenStore(path)) == 0


def test_filter_unseen_drops_known_and_duplicate_urls(tmp_path):
    store = SeenStore(tmp_path / "seen.json")
    store.add("https://a.test/old")
    unseen = store.filter_unseen(
        [
            article("https://a.test/old"),
            article("https://a.test/new"),
            article("https://a.test/new"),
        ]
    )
    assert [a.url for a in unseen] == ["https://a.test/new"]


def test_save_articles_writes_payload(tmp_path):
    path = save_articles([article("https://a.test/1")], tmp_path / "out" / "articles.json")
    data = json.loads(path.read_text())
    assert data["count"] == 1
    assert data["articles"][0] == {
        "url": "https://a.test/1",
        "title": "Car news",
        "summary": "s",
        "published": "2026-07-20T00:00:00+00:00",
        "source": "src",
    }


def test_save_articles_merges_without_duplicates(tmp_path):
    path = tmp_path / "articles.json"
    save_articles([article("https://a.test/1")], path)
    save_articles([article("https://a.test/1"), article("https://a.test/2")], path)
    data = json.loads(path.read_text())
    assert [a["url"] for a in data["articles"]] == ["https://a.test/1", "https://a.test/2"]


def test_save_articles_overwrites_corrupt_output(tmp_path):
    path = tmp_path / "articles.json"
    path.write_text("nonsense")
    save_articles([article("https://a.test/1")], path)
    assert json.loads(path.read_text())["count"] == 1
