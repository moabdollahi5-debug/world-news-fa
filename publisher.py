import html
import logging
import requests
from config import TELEGRAM_URL, CHAT_ID, REQUEST_TIMEOUT


def publish(item):
    label = "🚨 <b>خبر فوری ایران</b>" if item.get("urgent") else "🇮🇷 <b>خبر مهم ایران</b>"
    sources = "، ".join(item.get("sources", []))
    summary = (item.get("summary") or "").strip()
    summary_block = f"{html.escape(summary[:2600])}\n\n" if summary else ""
    body = (
        f"{label}\n\n<b>{html.escape(item['title'])}</b>\n\n"
        f"{summary_block}📰 <b>منابع:</b> {html.escape(sources)}\n"
        f"🔗 <a href=\"{html.escape(item['best_link'], quote=True)}\">مشاهده گزارش اصلی</a>\n\n"
        "🌐 <b>خبر جهان | @AkhbarJahanFA</b>"
    )
    response = requests.post(
        TELEGRAM_URL,
        json={"chat_id": CHAT_ID, "text": body, "parse_mode": "HTML", "disable_web_page_preview": False},
        timeout=REQUEST_TIMEOUT,
    )
    if not response.ok:
        logging.error("Telegram API error %s: %s", response.status_code, response.text)
        response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram rejected message: {data}")
    logging.info("Published Persian news: %s", item["title"])
