from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base

class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True)
    domain = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Subreddit(Base):
    __tablename__ = "subreddits"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    subscribers = Column(Integer, default=0)
    active_user_count = Column(Integer, default=0)

class CommunityScore(Base):
    __tablename__ = "community_scores"
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"))
    subreddit_id = Column(Integer, ForeignKey("subreddits.id", ondelete="CASCADE"))

    topic_match = Column(Float, default=0.0)
    mention_score = Column(Float, default=0.0)
    engagement_score = Column(Float, default=0.0)
    audience_score = Column(Float, default=0.0)
    freshness_score = Column(Float, default=0.0)
    business_value = Column(Float, default=0.0)

    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company")
    subreddit = relationship("Subreddit")

    __table_args__ = (
        UniqueConstraint("company_id", "subreddit_id", name="uq_company_subreddit"),
        Index("ix_scores_company_business_value", "company_id", "business_value"),
    )

class ContentItem(Base):
    __tablename__ = "content_items"
    id = Column(Integer, primary_key=True)
    source = Column(String, default="reddit")
    subreddit_id = Column(Integer, ForeignKey("subreddits.id", ondelete="SET NULL"), nullable=True)
    external_id = Column(String, index=True)
    url = Column(String, nullable=True)

    title = Column(Text, nullable=True)
    body = Column(Text, nullable=True)
    author = Column(String, nullable=True)
    score = Column(Integer, default=0)
    num_comments = Column(Integer, default=0)
    created_utc = Column(DateTime, nullable=True)

    raw_json = Column(Text, nullable=True)
    ingested_at = Column(DateTime, default=datetime.utcnow)

    subreddit = relationship("Subreddit")

    __table_args__ = (UniqueConstraint("source", "external_id", name="uq_source_external"),)

class Entity(Base):
    __tablename__ = "entities"
    id = Column(Integer, primary_key=True)
    canonical_name = Column(String, index=True, nullable=False)
    entity_type = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class EntityAlias(Base):
    __tablename__ = "entity_aliases"
    id = Column(Integer, primary_key=True)
    entity_id = Column(Integer, ForeignKey("entities.id", ondelete="CASCADE"))
    alias = Column(String, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    entity = relationship("Entity")

    __table_args__ = (UniqueConstraint("entity_id", "alias", name="uq_entity_alias"),)

class EntityMention(Base):
    __tablename__ = "entity_mentions"
    id = Column(Integer, primary_key=True)
    entity_id = Column(Integer, ForeignKey("entities.id", ondelete="CASCADE"))
    content_id = Column(Integer, ForeignKey("content_items.id", ondelete="CASCADE"))

    raw_text = Column(String, nullable=False)
    confidence = Column(Float, default=0.0)
    context = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    entity = relationship("Entity")
    content = relationship("ContentItem")

class Edge(Base):
    __tablename__ = "edges"
    id = Column(Integer, primary_key=True)
    subject_entity_id = Column(Integer, ForeignKey("entities.id", ondelete="CASCADE"))
    predicate = Column(String, index=True, nullable=False)
    object_entity_id = Column(Integer, ForeignKey("entities.id", ondelete="CASCADE"))

    confidence = Column(Float, default=0.5)
    evidence = Column(Text, nullable=True)
    content_id = Column(Integer, ForeignKey("content_items.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    subject = relationship("Entity", foreign_keys=[subject_entity_id])
    object = relationship("Entity", foreign_keys=[object_entity_id])