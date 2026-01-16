import re

# Map regex -> standardized predicate used in DB/graph
PATTERNS = [
    (re.compile(r"\bceo\b|\bchief executive\b", re.I), "CEO_OF"),
    (re.compile(r"\bfounder\b|\bco-founder\b", re.I), "FOUNDED"),
    (re.compile(r"\binvest(ed|or|ment)\b", re.I), "INVESTS_IN"),
    (re.compile(r"\bpartner(ed|ship)?\b", re.I), "PARTNERS_WITH"),
    (re.compile(r"\bacquire(d|s)?\b|\bacquisition\b", re.I), "ACQUIRED"),
    (re.compile(r"\bcompetitor\b|\brival\b", re.I), "COMPETES_WITH"),
    (re.compile(r"\bcriticiz(ed|es|ing)\b|\bslammed\b", re.I), "CRITICIZES"),
]


def infer_relations(text: str, entities):
    """
    entities: list of dicts like {"id": <entity_id>}
    Returns list of dicts compatible with Edge model columns.
    """
    if not text or len(entities) < 2:
        return []

    predicate = None
    for rx, p in PATTERNS:
        if rx.search(text):
            predicate = p
            break

    if not predicate:
        return []

    subj = entities[0]
    obj = entities[1]

    return [{
        "subject_entity_id": subj["id"],
        "predicate": predicate,
        "object_entity_id": obj["id"],
        "confidence": 0.75,
        "evidence": text[:400]
    }]