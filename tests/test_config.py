import json

import pytest

from newsagent.config import load_config, parse_config


def test_parse_config_defaults():
    config = parse_config({"websites": [{"name": "A", "url": "https://a.test/news"}]})
    assert config.date_range_days == 28
    assert config.websites[0].type == "listing"
    assert config.websites[0].feed_url == "https://a.test/news"


def test_rss_feed_url_prefers_rss_url():
    config = parse_config(
        {
            "websites": [
                {
                    "name": "B",
                    "url": "https://b.test/news",
                    "type": "RSS",
                    "rss_url": "https://b.test/rss",
                }
            ]
        }
    )
    website = config.websites[0]
    assert website.type == "rss"
    assert website.feed_url == "https://b.test/rss"


def test_keywords_are_lowercased():
    config = parse_config(
        {
            "websites": [{"url": "https://a.test"}],
            "keywords_boost": ["Maruti"],
            "exclude_keywords": ["Bike"],
        }
    )
    assert config.keywords_boost == ["maruti"]
    assert config.exclude_keywords == ["bike"]
    assert config.websites[0].name == "https://a.test"


@pytest.mark.parametrize(
    "raw",
    [
        {"websites": []},
        {"websites": [{"name": "no url"}]},
        {"websites": [{"url": "https://a.test"}], "date_range_days": 0},
        {"websites": [{"url": "https://a.test"}], "date_range_days": "7"},
    ],
)
def test_invalid_configs(raw):
    with pytest.raises(ValueError):
        parse_config(raw)


def test_load_config_from_file(tmp_path):
    path = tmp_path / "website.json"
    path.write_text(json.dumps({"websites": [{"url": "https://a.test"}], "date_range_days": 7}))
    assert load_config(path).date_range_days == 7
