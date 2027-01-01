
import os
import json
import html
import hashlib
import feedparser
import requests
from deep_translator import GoogleTranslator

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL_ID = os.environ["TELEGRAM_CHAT_ID"]

FEEDS = {
    "BBC": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "DW": "https://rss.dw.com/rdf/rss-en-all",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "UN News": "https://news.un.org/feed/subscribe/en/news/all/rss.xml",
}

STATE_FILE = "published.json"
MAX_NEWS = 3

translator = GoogleTranslator(source="auto", target="fa")


def load_published():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def save_published(items):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(list(items)[-500:], f, ensure_ascii=False)


def translate(text):
    if not text:
        return ""
    try:
        return translator.translate(text[:4000])
    except Exception:
        return text


def send_news(title, summary, source, link):
    message = (
        f"🌍 <b>{html.escape(title)}</b>\n\n"
        f"{html.escape(summary)}\n\n"
        f"📰 منبع: {html.escape(source)}\n"
        f"🔗 <a href=\"{html.escape(link, quote=True)}\">مشاهده خبر اصلی</a>\n\n"
        f"🌐 <b>خبر جهان | @AkhbarJahanFA</b>"
    )

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": CHANNEL_ID,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": False
        },
        timeout=30
    )

    if not response.ok:
    print("TELEGRAM ERROR DETAILS:")
    print(response.status_code)
    print(response.text)
    response.raise_for_status()


def main():
    published = load_published()
    new_count = 0

    for source, feed_url in FEEDS.items():
        if new_count >= MAX_NEWS:
            break

        try:
            feed = feedparser.parse(feed_url)

            for entry in feed.entries:
                if new_count >= MAX_NEWS:
                    break

                link = entry.get("link", "")
                title = entry.get("title", "")
                summary = entry.get("summary", "")

                if not link or not title:
                    continue

                news_id = hashlib.sha256(
                    link.encode("utf-8")
                ).hexdigest()

                if news_id in published:
                    continue

                clean_summary = html.unescape(
                    summary.replace("<br>", " ").replace("</p>", " ")
                )
                clean_summary = " ".join(clean_summary.split())

                translated_title = translate(title)
                translated_summary = translate(clean_summary)

                if not translated_summary:
                    translated_summary = "برای مطالعه جزئیات، خبر اصلی را دنبال کنید."

                send_news(
                    translated_title,
                    translated_summary[:2500],
                    source,
                    link
                )

                published.add(news_id)
                new_count += 1

        except Exception as error:
            print(f"Error in {source}: {error}")

    save_published(published)
    print(f"Published {new_count} news items.")


if __name__ == "__main__":
    main()
