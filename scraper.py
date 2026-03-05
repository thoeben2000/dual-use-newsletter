import feedparser
import requests
import certifi
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
import logging
from config import (
    RSS_FEEDS, GOOGLE_NEWS_FEEDS, TWITTER_ACCOUNTS,
    NITTER_INSTANCES, MAX_AGE_HOURS, MAX_ITEMS_PER_FEED
)

log = logging.getLogger(__name__)

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
})
SESSION.verify = certifi.where()

CUTOFF = datetime.now(timezone.utc) - timedelta(hours=MAX_AGE_HOURS)


def _parse_date(entry) -> datetime:
    for field in ("published_parsed", "updated_parsed"):
        t = getattr(entry, field, None)
        if t:
            return datetime(*t[:6], tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def _is_recent(entry) -> bool:
    return _parse_date(entry) >= CUTOFF


def _clean(text: str) -> str:
    if not text:
        return ""
    return BeautifulSoup(text, "html.parser").get_text(separator=" ").strip()


def _fetch_feed(url: str) -> feedparser.FeedParserDict:
    resp = SESSION.get(url, timeout=15)
    resp.raise_for_status()
    return feedparser.parse(resp.content)


def _parse_feed(feed_meta: dict, feed_type: str = "rss") -> list[dict]:
    items = []
    try:
        parsed = _fetch_feed(feed_meta["url"])
        count = 0
        for entry in parsed.entries:
            if not _is_recent(entry):
                continue
            url = entry.get("link", "")
            # Unwrap Google News redirect URLs
            if "news.google.com/rss/articles" in url:
                url = entry.get("link", url)
            items.append({
                "source": feed_meta["name"],
                "title": _clean(entry.get("title", "")),
                "url": url,
                "summary": _clean(entry.get("summary", ""))[:400],
                "date": _parse_date(entry),
                "type": feed_type,
            })
            count += 1
            if count >= MAX_ITEMS_PER_FEED:
                break
        log.info(f"  {feed_meta['name']}: {count} items")
    except Exception as e:
        log.warning(f"  SKIP {feed_meta['name']}: {e}")
    return items


def scrape_rss() -> list[dict]:
    log.info("Scraping RSS feeds...")
    items = []
    for feed in RSS_FEEDS:
        items.extend(_parse_feed(feed, "rss"))
    return items


def scrape_google_news() -> list[dict]:
    log.info("Scraping Google News feeds...")
    items = []
    for feed in GOOGLE_NEWS_FEEDS:
        items.extend(_parse_feed(feed, "google_news"))
    return items


def scrape_twitter() -> list[dict]:
    log.info("Scraping Twitter/X via Nitter...")
    items = []
    any_success = False
    for account in TWITTER_ACCOUNTS:
        fetched = False
        for instance in NITTER_INSTANCES:
            url = f"{instance}/{account['handle']}/rss"
            try:
                parsed = _fetch_feed(url)
                if not parsed.entries:
                    continue
                count = 0
                for entry in parsed.entries:
                    if not _is_recent(entry):
                        continue
                    items.append({
                        "source": f"@{account['handle']}",
                        "title": _clean(entry.get("title", ""))[:200],
                        "url": entry.get("link", "").replace(instance, "https://x.com"),
                        "summary": _clean(entry.get("summary", ""))[:400],
                        "date": _parse_date(entry),
                        "type": "twitter",
                    })
                    count += 1
                    if count >= MAX_ITEMS_PER_FEED:
                        break
                log.info(f"  @{account['handle']}: {count} items")
                fetched = True
                any_success = True
                break
            except Exception as e:
                log.debug(f"  Nitter {instance} @{account['handle']}: {e}")
        if not fetched:
            log.debug(f"  Nitter unavailable for @{account['handle']}")
    if not any_success:
        log.warning("All Nitter instances blocked — Twitter section will be empty")
    return items


def collect_all() -> list[dict]:
    """Collect and deduplicate all articles. Returns flat list sorted newest first."""
    all_items = []
    all_items.extend(scrape_rss())
    all_items.extend(scrape_google_news())
    all_items.extend(scrape_twitter())

    # Deduplicate by URL
    seen = set()
    unique = []
    for item in all_items:
        key = item["url"].split("?")[0].rstrip("/")
        if key and key not in seen:
            seen.add(key)
            unique.append(item)

    unique.sort(key=lambda x: x["date"], reverse=True)
    log.info(f"Total unique articles: {len(unique)}")
    return unique
