import logging

from collector import collect_all
from scoring import cluster_articles, score_article, normalize
from translator import translate_article, TranslationUnavailable
from publisher import publish
from storage import load_state, save_state, already_published, mark_published
from config import MAX_POSTS_PER_RUN, MIN_SCORE_TO_PUBLISH

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def main():
    logging.info("WORLD NEWS FA v2 started")

    state = load_state()
    articles = collect_all()
    logging.info("Collected %d candidate articles", len(articles))

    clusters = cluster_articles(articles)
    ranked = [score_article(item) for item in clusters]
    ranked.sort(key=lambda item: item["score"], reverse=True)

    published_count = 0

    for item in ranked:
        if published_count >= MAX_POSTS_PER_RUN:
            break

        if item["score"] < MIN_SCORE_TO_PUBLISH:
            continue

        if already_published(item, state):
            continue

        logging.info(
            "Candidate score=%s sources=%s title=%s",
            item["score"], len(item["sources"]), item["title"]
        )

        try:
            fa_title, fa_summary = translate_article(
                item["title"], item.get("summary", "")
            )
        except TranslationUnavailable as exc:
            logging.error("Skipped: Persian translation unavailable: %s", exc)
            continue

        # Do not publish empty or untranslated summaries.
        if not fa_title or not fa_summary:
            logging.warning("Skipped: translated title or summary is empty")
            continue

        publish(item, fa_title, fa_summary)
        mark_published(item, state)
        save_state(state)
        published_count += 1

    save_state(state)
    logging.info(
        "Finished. Collected=%d clusters=%d published=%d",
        len(articles), len(clusters), published_count
    )


if __name__ == "__main__":
    main()
