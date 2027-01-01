
import os
import json
import html
import hashlib
import requests
import feedparser

from html.parser import HTMLParser
from deep_translator import GoogleTranslator


# -------------------------------
# Telegram settings
# -------------------------------

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL_ID = os.environ["TELEGRAM_CHAT_ID"]

TELEGRAM_URL = (
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
)


# -------------------------------
# News sources
# -------------------------------

FEEDS = {
    "BBC": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "DW": "https://rss.dw.com/rdf/rss-en-all",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "UN News": "https://news.un.org/feed/subscribe/en/news/all/rss.xml",
}

MAX_NEWS = 3
STATE_FILE = "published.json"


# -------------------------------
# Translator
# -------------------------------

translator = GoogleTranslator(
    source="auto",
    target="fa"
)


# -------------------------------
# HTML cleaner
# -------------------------------

class TextExtractor(HTMLParser):

    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def clean_html(text):

    if not text:
        return ""

    parser = TextExtractor()

    try:
        parser.feed(text)
        result = " ".join(parser.parts)
    except Exception:
        result = text

    return " ".join(html.unescape(result).split())


# -------------------------------
# Published news history
# -------------------------------

def load_published():

    try:
        with open(STATE_FILE, "r", encoding="utf-8") as file:
            return set(json.load(file))

    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def save_published(items):

    with open(STATE_FILE, "w", encoding="utf-8") as file:
        json.dump(
            list(items)[-500:],
            file,
            ensure_ascii=False,
            indent=2
        )


# -------------------------------
# Translation
# -------------------------------

def translate(text):

    if not text:
        return ""

    try:
        return translator.translate(text[:4000])

    except Exception as error:
        print("TRANSLATION ERROR:", error)
        return text


# -------------------------------
# Telegram error
# -------------------------------

class TelegramAPIError(Exception):
    pass


# -------------------------------
# Send news to Telegram
# -------------------------------

def send_news(title, summary, source, link):

    message = (
        f"🌍 <b>{html.escape(title)}</b>\n\n"
        f"{html.escape(summary)}\n\n"
        f"📰 منبع: {html.escape(source)}\n"
        f"🔗 <a href=\"{html.escape(link, quote=True)}\">مشاهده خبر اصلی</a>\n\n"
        f"🌐 <b>خبر جهان | @AkhbarJahanFA</b>"
    )

    response = requests.post(
        TELEGRAM_URL,
        json={
            "chat_id": CHANNEL_ID,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": False
        },
        timeout=30
    )

    if not response.ok:

        print("\n========== TELEGRAM ERROR ==========")
        print("HTTP STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("====================================\n")

        raise TelegramAPIError(
            f"Telegram rejected the message: {response.status_code}"
        )

    result = response.json()

    if not result.get("ok"):
        raise TelegramAPIError(str(result))

    print("SUCCESS: News published to Telegram.")


# -------------------------------
# Main automation
# -------------------------------

def main():

    print("WORLD NEWS AUTOMATION STARTED")

    published = load_published()
    new_count = 0

    for source, feed_url in FEEDS.items():

        if new_count >= MAX_NEWS:
            break

        print(f"\nChecking source: {source}")

        try:

            feed = feedparser.parse(feed_url)

            if not feed.entries:
                print("No news found.")
                continue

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

                print("New article found:", title)

                clean_summary = clean_html(summary)

                translated_title = translate(title)
                translated_summary = translate(clean_summary)

                if not translated_summary:
                    translated_summary = (
                        "برای مطالعه جزئیات، خبر اصلی را دنبال کنید."
                    )

                send_news(
                    translated_title,
                    translated_summary[:2500],
                    source,
                    link
                )

                published.add(news_id)
                new_count += 1

        except TelegramAPIError:
            print("STOPPING: Telegram sending failed.")
            raise

        except Exception as error:
            print(f"FEED ERROR ({source}):", error)

    save_published(published)

    print("\n================================")
    print("Published news:", new_count)
    print("WORLD NEWS AUTOMATION FINISHED")
    print("================================")


# -------------------------------
# Run
# -------------------------------

if __name__ == "__main__":
    main()
