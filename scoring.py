import re
import hashlib
from difflib import SequenceMatcher
from datetime import datetime, timezone

URGENT_TERMS = [
    "فوری", "لحظاتی پیش", "زلزله", "زلزله", "انفجار", "آتش سوزی", "آتش‌سوزی",
    "سیل", "بهمن", "حادثه", "سقوط", "واژگونی", "کشته", "جان باخت", "جان‌باخت",
    "هشدار", "تعطیلی", "قطعی گسترده", "حمله", "درگیری", "بازداشت", "استعفا",
    "فوت", "درگذشت", "بحران", "اضطراری", "تصادف مرگبار",
]
HIGH_IMPACT_TERMS = [
    "رئیس جمهور", "رئیس‌جمهور", "دولت", "مجلس", "وزیر", "بانک مرکزی", "تورم",
    "نرخ ارز", "دلار", "سکه", "بورس", "بودجه", "حقوق", "بازنشستگان", "بنزین",
    "نفت", "گاز", "برق", "آب", "آلودگی هوا", "سلامت", "درمان", "دارو",
    "آموزش", "دانشگاه", "مدرسه", "اینترنت", "فناوری", "هوش مصنوعی", "خودرو",
    "مسکن", "اشتغال", "کارگران", "کشاورزی", "محیط زیست", "ورزش", "تیم ملی",
]


def normalize(text):
    text = (text or "").lower().replace("ي", "ی").replace("ك", "ک").replace("ۀ", "ه")
    text = text.replace("‌", " ")
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return " ".join(text.split())


def title_similarity(a, b):
    na, nb = normalize(a), normalize(b)
    if not na or not nb:
        return 0.0
    seq = SequenceMatcher(None, na, nb).ratio()
    ta, tb = set(na.split()), set(nb.split())
    overlap = len(ta & tb) / max(1, len(ta | tb))
    return max(seq, overlap * 1.35)


def cluster_articles(articles):
    clusters = []
    for article in sorted(articles, key=lambda x: x.get("trust", 0), reverse=True):
        matched = next((c for c in clusters if title_similarity(article["title"], c["title"]) >= 0.68), None)
        if matched:
            if article["source"] not in matched["sources"]:
                matched["sources"].append(article["source"])
            matched["articles"].append(article)
            if len(article.get("summary", "")) > len(matched.get("summary", "")):
                matched["summary"] = article["summary"]
            if article.get("trust", 0) > matched.get("trust", 0):
                matched.update(trust=article["trust"], best_link=article["link"], best_source=article["source"])
        else:
            clusters.append({
                "title": article["title"], "summary": article.get("summary", ""),
                "best_link": article["link"], "best_source": article["source"],
                "trust": article.get("trust", 0), "sources": [article["source"]],
                "articles": [article],
            })
    return clusters


def score_article(item):
    text = normalize(item["title"] + " " + item.get("summary", ""))
    source_score = min(20, int(item.get("trust", 3)) * 4)
    recency_score = 10
    dates = [a.get("published") for a in item.get("articles", []) if a.get("published")]
    if dates:
        try:
            dt = max(datetime.fromisoformat(d) for d in dates)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            age = max(0, (datetime.now(timezone.utc) - dt).total_seconds() / 3600)
            recency_score = 25 if age <= 1 else 22 if age <= 3 else 18 if age <= 8 else 12
        except Exception:
            pass
    source_count = len(set(item.get("sources", [])))
    corroboration = min(20, max(0, (source_count - 1) * 10))
    urgent_hits = sum(term in text for term in map(normalize, URGENT_TERMS))
    impact_hits = sum(term in text for term in map(normalize, HIGH_IMPACT_TERMS))
    topic_score = min(25, urgent_hits * 9 + impact_hits * 5)
    public_score = 10 if any(term in text for term in ["مردم", "میلیون", "میلیارد", "کشور", "استان", "شهروندان", "پژوهش", "تحقیق", "کشف"]) else 5
    score = min(100, source_score + recency_score + corroboration + topic_score + public_score)
    item["score"] = score
    item["urgent"] = urgent_hits > 0 and score >= 72
    item["event_key"] = hashlib.sha256(normalize(item["title"]).encode("utf-8")).hexdigest()
    return item
