import os

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

# RSS feeds that are publicly available; a failed feed is skipped and logged.
SOURCES = {
    "BBC World": ("https://feeds.bbci.co.uk/news/world/rss.xml", 5),
    "BBC Business": ("https://feeds.bbci.co.uk/news/business/rss.xml", 5),
    "BBC Technology": ("https://feeds.bbci.co.uk/news/technology/rss.xml", 5),
    "DW": ("https://rss.dw.com/rdf/rss-en-all", 5),
    "Al Jazeera": ("https://www.aljazeera.com/xml/rss/all.xml", 4),
    "UN News": ("https://news.un.org/feed/subscribe/en/news/all/rss.xml", 5),
    "NPR World": ("https://feeds.npr.org/1004/rss.xml", 5),
    "The Guardian World": ("https://www.theguardian.com/world/rss", 4),
    "The Guardian Business": ("https://www.theguardian.com/business/rss", 4),
    "The Guardian Technology": ("https://www.theguardian.com/technology/rss", 4),
    "TechCrunch": ("https://techcrunch.com/feed/", 4),
    "The Verge": ("https://www.theverge.com/rss/index.xml", 4),
    "Ars Technica": ("https://feeds.arstechnica.com/arstechnica/index", 4),
    "NASA": ("https://www.nasa.gov/news-release/feed/", 5),
    "CNBC World": ("https://www.cnbc.com/id/100727362/device/rss/rss.html", 4),
}

MAX_POSTS_PER_RUN = 3
MIN_SCORE_TO_PUBLISH = 70
URGENT_SCORE = 85
MAX_AGE_HOURS = 36
STATE_FILE = "state.json"
REQUEST_TIMEOUT = 20
