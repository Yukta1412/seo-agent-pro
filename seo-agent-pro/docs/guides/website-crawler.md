# Website crawler guide

The crawler is the first implemented feature in SEO Agent Pro. It collects page information only. It does not assign SEO scores, make recommendations, analyze the data, or create reports.

## Install

Use Python 3.12 or newer. From the project root, install the project and its declared dependencies:

```text
python -m pip install -e .
```

## Crawl a site

```text
seo-agent-crawl https://example.com --output crawl-results.json --max-pages 50
```

The crawler writes a JSON file with a `pages` list. Each page record can contain:

- `url`
- `status_code`
- `page_title`
- `meta_description`
- `h1` and `h2` lists
- `canonical_url`
- `robots_meta_tag`
- `images`, with `src` and `alt_text`
- `internal_links`
- `external_links`
- `error`, when a request could not be completed

## Crawl boundaries

- Only `http` and `https` URLs are considered.
- Only URLs with the same hostname as the starting URL are crawled.
- `robots.txt` is fetched first. If it cannot be safely read, the crawler does not fetch pages.
- A URL is visited at most once per crawl, and `--max-pages` provides a firm upper limit.
- A redirect outside the starting hostname is recorded but its destination is not parsed or crawled.

## Where the code lives

- `src/seo_agent_pro/modules/crawler/crawler.py` contains crawl flow and HTML collection.
- `robots.py` reads and applies robots.txt rules.
- `models.py` defines the collected-page shapes.
- `storage.py` writes JSON.
- `cli.py` provides the `seo-agent-crawl` command.