import html
import logging
import requests
from config import TELEGRAM_URL, CHAT_ID, REQUEST_TIMEOUT


def publish(item, fa_title, fa_summary):
    label = "🚨 <b>خبر فوری</b>" if item.get("urgent") else "🌍 <b>خبر مهم جهان</b>"
    sources = "، ".join(item.get("sources", []))
    body = (
        f"{label}\n\n"
        f"<b>{html.escape(fa_title)}</b>\n\n"
        f"{html.escape(fa_summary[:2800])}\n\n"
        f"📰 <b>منابع:</b> {html.escape(sources)}\n"
        f"🔗 <a href=\"{html.escape(item['best_link'], quote=True)}\">مشاهده گزارش اصلی</a>\n\n"
        f"🌐 <b>خبر جهان | @AkhbarJahanFA</b>"
    )

    response = requests.post(
        TELEGRAM_URL,
        json={
            "chat_id": CHAT_ID,
            "text": body,
            "parse_mode": "HTML",
            "disable_web_page_preview": False
        },
        timeout=REQUEST_TIMEOUT
    )

    if not response.ok:
        logging.error("Telegram API error %s: %s", response.status_code, response.text)
        response.raise_for_status()

    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram rejected message: {data}")
    logging.info("Published: %s", fa_title)
