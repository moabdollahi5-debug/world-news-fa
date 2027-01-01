import json
import os
import hashlib
from config import STATE_FILE


def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            data.setdefault("published_urls", [])
            data.setdefault("published_titles", [])
            data.setdefault("legacy_hashes", [])
            return data
        except (json.JSONDecodeError, OSError):
            pass
    legacy_hashes = []
    if os.path.exists("published.json"):
        try:
            with open("published.json", "r", encoding="utf-8") as f:
                old_data = json.load(f)
            if isinstance(old_data, list):
                legacy_hashes = old_data
        except (json.JSONDecodeError, OSError):
            pass
    return {"published_urls": [], "published_titles": [], "legacy_hashes": legacy_hashes}


def save_state(state):
    for key in ("published_urls", "published_titles", "legacy_hashes"):
        state[key] = state.get(key, [])[-3000:]
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def already_published(item, state):
    from scoring import normalize
    if item["best_link"] in set(state["published_urls"]):
        return True
    old_hash = hashlib.sha256(item["best_link"].encode("utf-8")).hexdigest()
    if old_hash in set(state.get("legacy_hashes", [])):
        return True
    return normalize(item["title"]) in set(state["published_titles"])


def mark_published(item, state):
    from scoring import normalize
    state["published_urls"].append(item["best_link"])
    state["published_titles"].append(normalize(item["title"]))
