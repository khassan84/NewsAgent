import json
from datetime import datetime, timedelta, timezone

from newsagent import cli, pipeline
from newsagent.models import Article

NOW = datetime(2026, 7, 26, tzinfo=timezone.utc)

CONFIG = {
    "date_range_days": 7,
    "websites": [{"name": "Site", "url": "https://site.test/news", "type": "listing"}],
    "keywords_boost": ["maruti"],
    "exclude_keywords": ["bike"],
}


def write_config(tmp_path):
    path = tmp_path / "website.json"
    path.write_text(json.dumps(CONFIG))
    return path


def fake_fetch(articles):
    def _fetch(website, session=None):
        return list(articles)

    return _fetch


def test_run_filters_saves_and_records_urls(tmp_path, monkeypatch):
    articles = [
        Article("https://site.test/car", "New car launched", "s", NOW - timedelta(days=1), "Site"),
        Article("https://site.test/old", "New car launched", "s", NOW - timedelta(days=40), "Site"),
        Article("https://site.test/bike", "Bike review", "s", NOW, "Site"),
    ]
    monkeypatch.setattr(pipeline, "fetch_website", fake_fetch(articles))

    result = pipeline.run(
        config_path=write_config(tmp_path),
        output_path=tmp_path / "articles.json",
        seen_path=tmp_path / "seen.json",
        now=NOW,
    )

    assert result.fetched == 3
    assert [a.url for a in result.articles] == ["https://site.test/car"]
    saved = json.loads((tmp_path / "articles.json").read_text())
    assert [a["url"] for a in saved["articles"]] == ["https://site.test/car"]
    # filtered-out URLs are still remembered so they are not re-evaluated
    assert set(json.loads((tmp_path / "seen.json").read_text())["urls"]) == {
        a.url for a in articles
    }


def test_second_run_skips_already_read_urls(tmp_path, monkeypatch):
    articles = [Article("https://site.test/car", "New car launched", "s", NOW, "Site")]
    monkeypatch.setattr(pipeline, "fetch_website", fake_fetch(articles))
    kwargs = dict(
        config_path=write_config(tmp_path),
        output_path=tmp_path / "articles.json",
        seen_path=tmp_path / "seen.json",
        now=NOW,
    )

    assert pipeline.run(**kwargs).new == 1
    second = pipeline.run(**kwargs)
    assert second.new == 0
    assert json.loads((tmp_path / "articles.json").read_text())["count"] == 1


def test_max_age_weeks_is_configurable(tmp_path, monkeypatch):
    articles = [Article("https://site.test/car", "New car", "s", NOW - timedelta(days=10), "Site")]
    monkeypatch.setattr(pipeline, "fetch_website", fake_fetch(articles))
    kwargs = dict(
        config_path=write_config(tmp_path),
        output_path=tmp_path / "articles.json",
        seen_path=tmp_path / "seen.json",
        now=NOW,
    )

    assert pipeline.run(max_age_weeks=1, **kwargs).kept == 0


def test_cli_runs_pipeline_with_arguments(tmp_path, monkeypatch):
    monkeypatch.setattr(
        pipeline,
        "fetch_website",
        fake_fetch([Article("https://site.test/car", "New car", "s", NOW)]),
    )
    config = write_config(tmp_path)
    exit_code = cli.main(
        [
            "--config",
            str(config),
            "--output",
            str(tmp_path / "out.json"),
            "--seen",
            str(tmp_path / "seen.json"),
            "--max-age-weeks",
            "52",
        ]
    )
    assert exit_code == 0
    assert (tmp_path / "out.json").exists()
