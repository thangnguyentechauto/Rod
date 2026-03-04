"""
Page models
"""
from sqlalchemy import Column, String, Text, DateTime, func, UUID as SQL_UUID, JSON
from datetime import datetime
import uuid

from src.db.database import Base


class Page(Base):
    """Facebook Page model"""
    __tablename__ = "pages"
    
    id = Column(SQL_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    facebook_page_id = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    access_token = Column(Text, nullable=False)  # Encrypted before storage
    thumbnail_url = Column(Text, nullable=True)
    status = Column(String(20), default="active", nullable=False, index=True)  # active, inactive
    reup_config = Column(JSON, nullable=True)  # ReupConfig as JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<Page {self.name}>"
