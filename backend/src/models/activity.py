"""
Activity logging model
"""
from sqlalchemy import Column, String, DateTime, func, UUID as SQL_UUID, JSON, ForeignKey
from datetime import datetime
import uuid

from src.db.database import Base


class ActivityLog(Base):
    """User activity logging"""
    __tablename__ = "activity_logs"
    
    id = Column(SQL_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(SQL_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String(255), nullable=False)  # create_page, approve_post, etc.
    resource_type = Column(String(50), nullable=True)  # page, post, etc.
    resource_id = Column(String(100), nullable=True)
    metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    
    def __repr__(self):
        return f"<ActivityLog {self.action}>"
