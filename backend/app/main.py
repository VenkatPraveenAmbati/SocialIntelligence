from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text

from .db import Base, engine, get_db
from .models import Company, CommunityScore, Entity, EntityMention, Edge, Subreddit, ContentItem
from .schemas import CompanyIn, CompanyOut, ScoreOut, EntityOut, EntityMentionOut, EdgeOut
from .services import (
    upsert_company, guess_company_name_from_domain,
    upsert_subreddit, compute_scores, ingest_top5, extract_entities_and_edges
)
from .reddit import search_reddit_posts

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Social Intelligence Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # demo only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------
# Health checks
# -------------------------
@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB connection failed: {e}")

# -------------------------
# Core API
# -------------------------
@app.post("/companies", response_model=CompanyOut)
def create_company(data: CompanyIn, db: Session = Depends(get_db)):
    name = data.name or guess_company_name_from_domain(data.domain)
    return upsert_company(db, data.domain, name)

@app.post("/companies/{company_id}/run_discovery")
def run_discovery(company_id: int, db: Session = Depends(get_db)):
    company = db.query(Company).get(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    keywords = [company.name, company.domain]

    subs = set()
    for k in keywords:
        try:
            for p in search_reddit_posts(k):
                if p.get("subreddit"):
                    subs.add(p["subreddit"])
        except Exception as e:
            print(f"[WARN] Reddit search failed for '{k}': {e}")

    if not subs:
        subs = {"MachineLearning", "datascience", "artificial", "LangChain", "OpenAI"}

    sr_objs = []
    for s in list(subs)[:50]:
        try:
            sr_objs.append(upsert_subreddit(db, s))
        except Exception as e:
            print(f"[WARN] upsert_subreddit failed for r/{s}: {e}")

    if not sr_objs:
        raise HTTPException(status_code=500, detail="No subreddits could be loaded")

    scored = compute_scores(db, company, sr_objs, keywords)
    top5 = [s for s, _ in scored[:5]]

    ingest_top5(db, top5)
    extract_entities_and_edges(db)

    return {
        "company": {"id": company.id, "name": company.name, "domain": company.domain},
        "top_subreddits": [s.name for s in top5],
        "note": "If Reddit rate-limits (429), defaults are used and discovery continues."
    }

@app.get("/companies/{company_id}/communities", response_model=list[ScoreOut])
def communities(company_id: int, db: Session = Depends(get_db)):
    return (
        db.query(CommunityScore)
        .filter_by(company_id=company_id)
        .order_by(CommunityScore.business_value.desc())
        .all()
    )

@app.get("/entities", response_model=list[EntityOut])
def entities(db: Session = Depends(get_db)):
    return db.query(Entity).limit(200).all()

@app.get("/entities/{entity_id}/mentions", response_model=list[EntityMentionOut])
def mentions(entity_id: int, db: Session = Depends(get_db)):
    return db.query(EntityMention).filter_by(entity_id=entity_id).all()

@app.get("/graph/edges", response_model=list[EdgeOut])
def edges(db: Session = Depends(get_db)):
    return db.query(Edge).limit(200).all()

# -------------------------
# Level 2: Explain + evidence endpoints
# -------------------------

@app.get("/graph/edges/view")
def edges_view(db: Session = Depends(get_db)):
    rows = (
        db.query(
            Edge.id,
            Edge.predicate,
            Edge.confidence,
            Entity.canonical_name.label("subject"),
            EntityMention.raw_text.label("subject_raw"),
            EntityMention.context.label("context"),
            EntityMention.content_id.label("content_id"),
            EntityMention.confidence.label("mention_confidence"),
        )
        .join(Entity, Entity.id == Edge.subject_entity_id)
        .join(EntityMention, EntityMention.entity_id == Entity.id)
        .limit(100)
        .all()
    )

    return [
        {
            "edge_id": r.id,
            "predicate": r.predicate,
            "confidence": float(r.confidence) if r.confidence is not None else None,
            "subject": r.subject,
            "subject_raw": r.subject_raw,
            "mention_confidence": float(r.mention_confidence) if r.mention_confidence is not None else None,
            "content_id": r.content_id,
            "context": r.context,
        }
        for r in rows
    ]

@app.get("/graph/edges/{edge_id}/evidence")
def edge_evidence(edge_id: int, db: Session = Depends(get_db)):
    edge = db.query(Edge).filter(Edge.id == edge_id).first()
    if not edge:
        raise HTTPException(status_code=404, detail="Edge not found")

    subject = db.query(Entity).filter(Entity.id == edge.subject_entity_id).first()
    obj = db.query(Entity).filter(Entity.id == edge.object_entity_id).first()

    ci = None
    sr = None
    if edge.content_id:
        ci = db.query(ContentItem).filter(ContentItem.id == edge.content_id).first()
        if ci:
            sr = db.query(Subreddit).filter(Subreddit.id == ci.subreddit_id).first()

    return {
        "edge": {
            "id": edge.id,
            "predicate": edge.predicate,
            "confidence": float(edge.confidence) if edge.confidence is not None else None,
            "evidence": edge.evidence,
            "created_at": str(edge.created_at) if edge.created_at else None,
        },
        "subject": {
            "id": subject.id if subject else None,
            "canonical_name": subject.canonical_name if subject else None,
            "entity_type": subject.entity_type if subject else None,
        },
        "object": {
            "id": obj.id if obj else None,
            "canonical_name": obj.canonical_name if obj else None,
            "entity_type": obj.entity_type if obj else None,
        },
        "content_item": {
            "id": ci.id if ci else None,
            "title": ci.title if ci else None,
            "created_utc": str(ci.created_utc) if ci and ci.created_utc else None,
            "subreddit": sr.name if sr else None,
        },
    }

@app.get("/companies/{company_id}/communities/explain")
def communities_explain(company_id: int, db: Session = Depends(get_db)):
    company = db.query(Company).get(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    rows = (
        db.query(CommunityScore, Subreddit)
        .join(Subreddit, Subreddit.id == CommunityScore.subreddit_id)
        .filter(CommunityScore.company_id == company_id)
        .order_by(CommunityScore.business_value.desc())
        .limit(20)
        .all()
    )

    out = []
    for cs, sr in rows:
        out.append({
            "company": {"id": company.id, "name": company.name, "domain": company.domain},
            "subreddit": {
                "id": sr.id,
                "name": sr.name,
                "title": sr.title,
                "subscribers": sr.subscribers,
            },
            "score": {
                "topic_match": float(cs.topic_match) if cs.topic_match is not None else None,
                "mention_score": float(cs.mention_score) if cs.mention_score is not None else None,
                "engagement_score": float(cs.engagement_score) if cs.engagement_score is not None else None,
                "audience_score": float(cs.audience_score) if cs.audience_score is not None else None,
                "freshness_score": float(cs.freshness_score) if cs.freshness_score is not None else None,
                "business_value": float(cs.business_value) if cs.business_value is not None else None,
            },
            "explain": (
                f"topic_match={cs.topic_match:.2f}, mentions={cs.mention_score:.2f}, "
                f"engagement={cs.engagement_score:.2f}, audience={cs.audience_score:.2f}, "
                f"freshness={cs.freshness_score:.2f} -> business_value={cs.business_value:.2f}"
                if all(v is not None for v in [cs.topic_match, cs.mention_score, cs.engagement_score, cs.audience_score, cs.freshness_score, cs.business_value])
                else "score components incomplete"
            ),
        })

    return out