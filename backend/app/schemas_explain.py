from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CommunityExplainOut(BaseModel):
    subreddit_id: int
    subreddit_name: str
    business_value: float
    topic_match: float
    mention_score: float
    engagement_score: float
    audience_score: float
    freshness_score: float
    keywords_used: list[str]

class GraphEdgeViewOut(BaseModel):
    id: int
    subject_entity_id: int
    subject_name: str
    predicate: str
    object_entity_id: int
    object_name: str
    confidence: float
    evidence: Optional[str] = None
    content_id: Optional[int] = None
    created_at: Optional[datetime] = None

class EdgeEvidenceOut(BaseModel):
    edge_id: int
    predicate: str
    confidence: float
    evidence: Optional[str]
    content_id: Optional[int]
    content_title: Optional[str]
    content_body: Optional[str]