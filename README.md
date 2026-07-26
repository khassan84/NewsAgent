# NewsAgent

Collects car news from the sites listed in `website.json`, keeps only car-related
articles published in the last 4 weeks, and saves them as JSON. URLs that have
already been read are recorded so later runs skip them.

## Install

```bash
pip install -r requirements-dev.txt
```

## Run

```bash
python -m newsagent.cli                     # uses website.json
python -m newsagent.cli --max-age-weeks 2 --output articles.json --seen seen_urls.json
```

Outputs:

- `articles.json` — `{ "generated_at", "count", "articles": [{ url, title, summary, published, source }] }`,
  merged with previously saved articles.
- `seen_urls.json` — every URL fetched so far (including filtered-out ones), skipped on the next run.

## Configuration (`website.json`)

```json
{
  "date_range_days": 7,
  "websites": [
    {"name": "CarDekho", "url": "https://www.cardekho.com/india-car-news", "type": "listing",
     "selectors": {"article": ".news-item", "title": "h2 a", "link": "h2 a", "date": ".date", "summary": ".summary"}},
    {"name": "Motor1", "url": "https://www.motor1.com/news/", "type": "rss", "rss_url": "https://www.motor1.com/rss/news/"}
  ],
  "keywords_boost": ["car", "suv", "ev"],
  "exclude_keywords": ["bike", "motorcycle"]
}
```

`type` is `listing` (HTML scraping with CSS `selectors`) or `rss`. `keywords_boost`
adds to the built-in car vocabulary; `exclude_keywords` drops matching articles.

## Tests

```bash
pytest -q --cov=newsagent
ruff check . && ruff format --check .
```
