from sqlalchemy.orm import Session
from datetime import datetime
from . import reddit, scoring
from .models import (
    Company, Subreddit, CommunityScore, ContentItem,
    Entity, EntityAlias, EntityMention, Edge
)
from .nlp_entities import extract_candidates, normalize_alias
from .nlp_relations import infer_relations


def guess_company_name_from_domain(domain: str) -> str:
    base = domain.replace("www.", "").split(".")[0]
    return base


def upsert_company(db: Session, domain: str, name: str | None):
    c = db.query(Company).filter(Company.domain == domain).first()
    if not c:
        c = Company(domain=domain, name=name)
        db.add(c)
        db.commit()
        db.refresh(c)
    return c


def upsert_subreddit(db: Session, name: str):
    sr = db.query(Subreddit).filter(Subreddit.name == name).first()
    if sr:
        return sr

    about = reddit.get_subreddit_about(name)
    sr = Subreddit(**about)
    db.add(sr)
    db.commit()
    db.refresh(sr)
    return sr


def compute_scores(db, company, subreddits, keywords):
    max_subs = max([s.subscribers for s in subreddits] + [1])
    scored = []

    for sr in subreddits:
        # Don’t let Reddit errors kill the whole scoring run
        try:
            posts = reddit.get_subreddit_new(sr.name, limit=30)
        except Exception as e:
            print(f"[WARN] Reddit fetch failed for r/{sr.name}: {e}")
            posts = []

        text = (sr.title or "") + " " + (sr.description or "")
        topic = scoring.topic_similarity(text, keywords)

        mentions = sum(
            1 for p in posts
            if any(k.lower() in ((p.get("title") or "") + (p.get("selftext") or "")).lower() for k in keywords)
        )

        engagement = sum((p.get("score") or 0) + (p.get("num_comments") or 0) for p in posts)

        freshness = 0.5
        audience = scoring.log_norm(sr.subscribers, max_subs)

        business = scoring.business_value_score(
            topic,
            scoring.norm01(mentions, 10),
            scoring.log_norm(engagement, 2000),
            audience,
            freshness
        )

        cs = db.query(CommunityScore).filter_by(
            company_id=company.id,
            subreddit_id=sr.id
        ).first()

        if not cs:
            cs = CommunityScore(company_id=company.id, subreddit_id=sr.id)

        cs.topic_match = topic
        cs.mention_score = scoring.norm01(mentions, 10)
        cs.engagement_score = scoring.log_norm(engagement, 2000)
        cs.audience_score = audience
        cs.freshness_score = freshness
        cs.business_value = business

        db.add(cs)
        scored.append((sr, business))

    db.commit()
    return sorted(scored, key=lambda x: x[1], reverse=True)


def ingest_top5(db, subreddits):
    for sr in subreddits:
        try:
            posts = reddit.get_subreddit_new(sr.name, limit=50)
        except Exception as e:
            print(f"[WARN] Reddit fetch failed for r/{sr.name}: {e}")
            continue

        for p in posts:
            if db.query(ContentItem).filter_by(external_id=p["id"]).first():
                continue

            ci = ContentItem(
                subreddit_id=sr.id,
                external_id=p["id"],
                title=p.get("title"),
                body=p.get("selftext"),
                score=p.get("score", 0),
                num_comments=p.get("num_comments", 0),
                created_utc=reddit.to_dt(p.get("created_utc")),
            )
            db.add(ci)

        db.commit()


def extract_entities_and_edges(db: Session):
    """
    Reads ContentItems, extracts entities + mentions, then infers edges.
    Key fix: map infer_relations() keys (subject_id/object_id) -> Edge columns.
    Also: avoid duplicate edges per content item.
    """
    items = db.query(ContentItem).order_by(ContentItem.id.desc()).limit(200).all()

    for ci in items:
        text = (ci.title or "") + " " + (ci.body or "")
        if not text.strip():
            continue

        cands = extract_candidates(text)
        resolved = []

        # --- entity upsert + mentions ---
        for etype, raw in cands[:10]:
            raw = (raw or "").strip()
            if not raw:
                continue

            alias = normalize_alias(raw)

            entity = db.query(Entity).filter(Entity.canonical_name == raw).first()
            if not entity:
                entity = Entity(canonical_name=raw, entity_type=etype)
                db.add(entity)
                db.commit()
                db.refresh(entity)

                db.add(EntityAlias(entity_id=entity.id, alias=alias))
                db.commit()

            # Mention (you may later dedupe mentions similarly)
            db.add(EntityMention(
                entity_id=entity.id,
                content_id=ci.id,
                raw_text=raw,
                confidence=0.90,
                context=text[:300]
            ))

            resolved.append({"id": entity.id})

        db.commit()

        # --- infer relations -> edges ---
        if len(resolved) < 2:
            continue

        rels = infer_relations(text, resolved)
        if not rels:
            continue

        for r in rels:
            subject_eid = r.get("subject_entity_id") or r.get("subject_id")
            object_eid = r.get("object_entity_id") or r.get("object_id")
            predicate = r.get("predicate")

            if not subject_eid or not object_eid or not predicate:
                continue

            confidence = r.get("confidence")
            if confidence is None:
                confidence = r.get("weight", 0.75)

            evidence = r.get("evidence")

            # ✅ Deduplicate edges for this content item
            exists = db.query(Edge).filter_by(
                subject_entity_id=subject_eid,
                object_entity_id=object_eid,
                predicate=predicate,
                content_id=ci.id
            ).first()

            if exists:
                continue

            db.add(Edge(
                subject_entity_id=subject_eid,
                object_entity_id=object_eid,
                predicate=predicate,
                confidence=confidence,
                evidence=evidence,
                content_id=ci.id,
                created_at=datetime.utcnow(),
            ))

        db.commit()