"""
Post models (Reup and Source)
"""
from sqlalchemy import Column, String, Text, DateTime, func, UUID as SQL_UUID, Integer, ForeignKey, ARRAY, Boolean, JSON
from datetime import datetime
import uuid

from src.db.database import Base


class SourcePost(Base):
    """Original post from Facebook"""
    __tablename__ = "source_posts"
    
    id = Column(SQL_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    page_id = Column(SQL_UUID(as_uuid=True), ForeignKey("pages.id"), nullable=False, index=True)
    facebook_post_id = Column(String(100), unique=True, nullable=False, index=True)
    content = Column(Text, nullable=True)
    media_urls = Column(ARRAY(String), nullable=True)
    original_likes = Column(Integer, default=0)
    original_comments = Column(Integer, default=0)
    original_shares = Column(Integer, default=0)
    posted_at = Column(DateTime(timezone=True), nullable=False)
    fetched_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<SourcePost {self.facebook_post_id}>"


class ReupPost(Base):
    """Repost to be published"""
    __tablename__ = "reup_posts"
    
    id = Column(SQL_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_post_id = Column(SQL_UUID(as_uuid=True), ForeignKey("source_posts.id"), nullable=False)
    page_id = Column(SQL_UUID(as_uuid=True), ForeignKey("pages.id"), nullable=False, index=True)
    status = Column(String(20), default="pending", nullable=False, index=True)  # pending, approved, posted, rejected, failed
    hashtags = Column(ARRAY(String), nullable=True)
    append_source = Column(Boolean, default=True)
    facebook_post_id = Column(String(100), nullable=True)  # After successful posting
    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    posted_at = Column(DateTime(timezone=True), nullable=True)
    rejected_reason = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    
    def __repr__(self):
        return f"<ReupPost {self.status}>"
