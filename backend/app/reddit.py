import requests
from datetime import datetime
from dateutil import tz
import time

UA = "social-intel-engine/0.1 (contact: demo@example.com)"

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": UA,
    "Accept": "application/json",
})

TIMEOUT = 15

def _safe_get(url: str, params=None):
    try:
        r = SESSION.get(url, params=params, timeout=TIMEOUT)
        if r.status_code in (429, 403):
            print(f"[WARN] Reddit blocked request {url} ({r.status_code})")
            return {}
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        print(f"[WARN] Reddit request failed: {e}")
        return {}

def search_reddit_posts(query: str, limit: int = 50):
    url = "https://www.reddit.com/search.json"
    data = _safe_get(url, params={
        "q": query,
        "limit": limit,
        "sort": "new",
        "t": "day"
    })

    items = []
    for c in data.get("data", {}).get("children", []):
        items.append(c.get("data", {}))
    return items

def get_subreddit_about(name: str):
    url = f"https://www.reddit.com/r/{name}/about.json"
    d = _safe_get(url).get("data", {}) or {}

    return {
        "name": d.get("display_name") or name,
        "title": d.get("title"),
        "description": d.get("public_description") or d.get("description"),
        "subscribers": int(d.get("subscribers") or 0),
        "active_user_count": int(d.get("active_user_count") or 0),
    }

def get_subreddit_new(name: str, limit: int = 50):
    url = f"https://www.reddit.com/r/{name}/new.json"
    data = _safe_get(url, params={"limit": limit})

    posts = []
    for c in data.get("data", {}).get("children", []):
        posts.append(c.get("data", {}))

    # small delay to avoid throttling
    time.sleep(0.5)
    return posts

def to_dt(utc_seconds: float):
    if not utc_seconds:
        return None
    return datetime.fromtimestamp(utc_seconds, tz=tz.UTC).replace(tzinfo=None)