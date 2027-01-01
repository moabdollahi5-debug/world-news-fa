import re
import hashlib
from difflib import SequenceMatcher
from datetime import datetime, timezone


URGENT_TERMS = [
    "breaking", "urgent", "just in", "emergency", "earthquake", "explosion",
    "attack", "invasion", "ceasefire", "coup", "resigns", "resignation",
    "killed", "dead", "massive", "crash", "disaster", "warning", "alert",
    "sanctions", "missile", "nuclear", "outage", "wildfire", "flood"
]
HIGH_IMPACT_TERMS = [
    "president", "prime minister", "government", "election", "war", "conflict",
    "economy", "inflation", "interest rate", "central bank", "trade",
    "artificial intelligence", "ai ", "openai", "google", "microsoft",
    "nasa", "space", "climate", "pandemic", "who", "united nations",
    "supreme court", "parliament", "security", "technology", "cyber"
]


def normalize(text):
    text = text.lower()
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return " ".join(text.split())


def title_similarity(a, b):
    na, nb = normalize(a), normalize(b)
    if not na or not nb:
        return 0.0
    return SequenceMatcher(None, na, nb).ratio()


def cluster_articles(articles):
    clusters = []
    for article in sorted(articles, key=lambda x: x.get("trust", 0), reverse=True):
        matched = None
        for cluster in clusters:
            if title_similarity(article["title"], cluster["title"]) >= 0.78:
                matched = cluster
                break
        if matched:
            if article["source"] not in matched["sources"]:
                matched["sources"].append(article["source"])
            matched["articles"].append(article)
            if len(article.get("summary", "")) > len(matched.get("summary", "")):
                matched["summary"] = article["summary"]
            if article.get("trust", 0) > matched.get("trust", 0):
                matched["trust"] = article["trust"]
                matched["best_link"] = article["link"]
                matched["best_source"] = article["source"]
        else:
            clusters.append({
                "title": article["title"],
                "summary": article["summary"],
                "best_link": article["link"],
                "best_source": article["source"],
                "trust": article.get("trust", 0),
                "sources": [article["source"]],
                "articles": [article],
            })
    return clusters


def score_article(item):
    title = item["title"].lower()
    text = (title + " " + item.get("summary", "")).lower()

    # Source reliability (0-20)
    source_score = min(20, int(item.get("trust", 3)) * 4)

    # Recency (0-25)
    recency_score = 12
    published = item["articles"][0].get("published") if item.get("articles") else ""
    if published:
        try:
            dt = datetime.fromisoformat(published)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            age = (datetime.now(timezone.utc) - dt).total_seconds() / 3600
            recency_score = 25 if age <= 1 else 22 if age <= 3 else 18 if age <= 8 else 12
        except Exception:
            pass

    # Multi-source corroboration (0-20)
    source_count = len(set(item.get("sources", [])))
    corroboration = min(20, max(0, (source_count - 1) * 10))

    # Topic importance (0-25)
    urgent_hits = sum(1 for term in URGENT_TERMS if term in text)
    impact_hits = sum(1 for term in HIGH_IMPACT_TERMS if term in text)
    topic_score = min(25, urgent_hits * 8 + impact_hits * 5)

    # Public-interest / information value (0-10)
    public_score = 5
    if any(term in text for term in [
        "people", "million", "billion", "global", "worldwide", "country",
        "citizens", "new study", "research", "discovery", "launch"
    ]):
        public_score = 10

    score = min(100, source_score + recency_score + corroboration + topic_score + public_score)
    urgent = urgent_hits > 0 and score >= 75
    item["score"] = score
    item["urgent"] = urgent
    item["event_key"] = hashlib.sha256(normalize(item["title"]).encode()).hexdigest()
    return item
