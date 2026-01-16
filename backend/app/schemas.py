from pydantic import BaseModel
from typing import Optional

class CompanyIn(BaseModel):
    domain: str
    name: Optional[str] = None

class CompanyOut(BaseModel):
    id: int
    domain: str
    name: Optional[str] = None
    class Config:
        from_attributes = True

class SubredditOut(BaseModel):
    id: int
    name: str
    title: Optional[str] = None
    subscribers: int
    active_user_count: int
    class Config:
        from_attributes = True

class ScoreOut(BaseModel):
    subreddit: SubredditOut
    topic_match: float
    mention_score: float
    engagement_score: float
    audience_score: float
    freshness_score: float
    business_value: float
    class Config:
        from_attributes = True

class EntityOut(BaseModel):
    id: int
    canonical_name: str
    entity_type: Optional[str] = None
    class Config:
        from_attributes = True

class EntityMentionOut(BaseModel):
    id: int
    raw_text: str
    confidence: float
    context: Optional[str] = None
    content_id: int
    class Config:
        from_attributes = True

class EdgeOut(BaseModel):
    id: int
    subject: EntityOut
    predicate: str
    object: EntityOut
    confidence: float
    evidence: Optional[str] = None
    class Config:
        from_attributes = True