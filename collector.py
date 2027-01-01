import re
import time
import html
import logging
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser

import feedparser
import requests

from config import SOURCES, REQUEST_TIMEOUT, MAX_AGE_HOURS


class _TextOnly(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def clean_text(value):
    parser = _TextOnly()
    try:
        parser.feed(value or "")
        text = " ".join(parser.parts)
    except Exception:
        text = value or ""
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def parse_date(entry):
    for key in ("published", "updated", "created"):
        raw = entry.get(key)
        if not raw:
            continue
        try:
            dt = parsedate_to_datetime(raw)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except Exception:
            pass
    for key in ("published_parsed", "updated_parsed"):
        parsed = entry.get(key)
        if parsed:
            try:
                return datetime(*parsed[:6], tzinfo=timezone.utc)
            except Exception:
                pass
    return None


def collect_all():
    collected = []
    for source, (feed_url, trust) in SOURCES.items():
        try:
            response = requests.get(
                feed_url,
                timeout=REQUEST_TIMEOUT,
                headers={"User-Agent": "WorldNewsFA/2.0 (RSS news reader)"}
            )
            response.raise_for_status()
            feed = feedparser.parse(response.content)

            if feed.bozo and not feed.entries:
                logging.warning("Feed parse problem: %s", source)
                continue

            for entry in feed.entries[:40]:
                link = entry.get("link", "").strip()
                title = clean_text(entry.get("title", ""))
                summary = clean_text(
                    entry.get("summary", "") or entry.get("description", "")
                )
                if not link or not title:
                    continue

                published = parse_date(entry)
                if published:
                    age_hours = (datetime.now(timezone.utc) - published).total_seconds() / 3600
                    if age_hours > MAX_AGE_HOURS:
                        continue

                collected.append({
                    "source": source,
                    "trust": trust,
                    "link": link,
                    "title": title,
                    "summary": summary[:5000],
                    "published": published.isoformat() if published else "",
                })

            logging.info("%s: %d feed entries scanned", source, len(feed.entries))

        except Exception as exc:
            logging.warning("Source unavailable (%s): %s", source, exc)

        time.sleep(0.25)

    return collected
