import re
import spacy
from rapidfuzz import fuzz

nlp = spacy.load("en_core_web_sm")

HANDLE_RE = re.compile(r"@([A-Za-z0-9_]{2,30})")
DOMAIN_RE = re.compile(r"\b([a-z0-9-]+\.[a-z]{2,})\b", re.I)

def normalize_alias(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[^a-z0-9\s@.\-]", " ", s)
    s = s.replace("@", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s

def extract_candidates(text: str):
    cands = []
    if not text:
        return cands

    for m in HANDLE_RE.finditer(text):
        cands.append(("ORG", m.group(0)))

    for m in DOMAIN_RE.finditer(text):
        cands.append(("ORG", m.group(1)))

    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ in {"PERSON", "ORG", "PRODUCT"}:
            cands.append((ent.label_, ent.text))
    return cands

def confidence_for_match(raw: str, canonical: str) -> float:
    a = normalize_alias(raw)
    b = normalize_alias(canonical)
    if a == b:
        return 0.98
    score = fuzz.token_set_ratio(a, b) / 100.0
    if score >= 0.95:
        return 0.92
    if score >= 0.88:
        return 0.85
    if score >= 0.80:
        return 0.78
    if score >= 0.72:
        return 0.70
    return 0.0