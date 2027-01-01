import logging
import re
import time
from deep_translator import GoogleTranslator


class TranslationUnavailable(Exception):
    pass


def has_persian(text):
    persian_chars = re.findall(r"[\u0600-\u06FF]", text or "")
    return len(persian_chars) >= 4


def translate_article(title, summary):
    # Translate title + summary in one request to reduce rate-limit pressure.
    marker = "\n\n###SUMMARY###\n\n"
    combined = title.strip() + marker + (summary or "").strip()
    translator = GoogleTranslator(source="auto", target="fa")

    delays = (5, 15, 30, 60)
    last_error = None

    for attempt, delay in enumerate(delays, start=1):
        try:
            translated = translator.translate(combined[:4500])
            if not translated or marker not in translated:
                raise TranslationUnavailable("Translation response was incomplete.")

            fa_title, fa_summary = translated.split(marker, 1)
            fa_title, fa_summary = fa_title.strip(), fa_summary.strip()

            if not has_persian(fa_title) or (summary and not has_persian(fa_summary)):
                raise TranslationUnavailable("Persian-language validation failed.")

            return fa_title, fa_summary

        except Exception as exc:
            last_error = exc
            logging.warning("Translation attempt %d failed: %s", attempt, exc)
            if attempt < len(delays):
                time.sleep(delay)

    raise TranslationUnavailable(str(last_error))
