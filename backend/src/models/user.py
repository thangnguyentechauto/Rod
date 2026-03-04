"""
Authentication models and schemas
"""
from sqlalchemy import Column, String, Boolean, DateTime, func, UUID as SQL_UUID
from sqlalchemy.sql import expression
from datetime import datetime
import uuid

from src.db.database import Base


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"
    
    id = Column(SQL_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    role = Column(String(20), default="viewer", nullable=False)  # admin, editor, viewer
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<User {self.email}>"
