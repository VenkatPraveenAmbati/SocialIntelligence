import math
from rapidfuzz import fuzz

def norm01(x, max_x):
    if max_x <= 0:
        return 0.0
    return max(0.0, min(1.0, x / max_x))

def log_norm(x, max_x):
    if x <= 0 or max_x <= 0:
        return 0.0
    return max(0.0, min(1.0, math.log(1 + x) / math.log(1 + max_x)))

def topic_similarity(text: str, keywords: list[str]) -> float:
    if not text:
        return 0.0
    t = text.lower()
    scores = []
    for kw in keywords:
        scores.append(fuzz.partial_ratio(kw.lower(), t) / 100.0)
    return max(scores) if scores else 0.0

def business_value_score(topic, mentions, engagement, audience, freshness):
    return (
        0.30 * topic +
        0.25 * mentions +
        0.20 * engagement +
        0.15 * audience +
        0.10 * freshness
    )