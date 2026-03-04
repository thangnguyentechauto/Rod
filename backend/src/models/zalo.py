"""
Zalo integration models
"""
from sqlalchemy import Column, String, Text, DateTime, func, UUID as SQL_UUID, Boolean, JSON, Integer, ForeignKey
from datetime import datetime
import uuid

from src.db.database import Base


class ZaloMessage(Base):
    """Zalo message storage"""
    __tablename__ = "zalo_messages"
    
    id = Column(SQL_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(String(100), nullable=False, index=True)
    sender_id = Column(String(100), nullable=True)
    sender_name = Column(String(255), nullable=True)
    message_type = Column(String(20), default="text", nullable=False)  # text, file, image
    content = Column(Text, nullable=True)
    file_url = Column(Text, nullable=True)
    file_type = Column(String(10), nullable=True)  # pdf, docx, doc, etc.
    summarized = Column(Boolean, default=False, nullable=False, index=True)
    summary_batch_id = Column(SQL_UUID(as_uuid=True), nullable=True)
    received_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<ZaloMessage {self.id}>"


class SummaryLog(Base):
    """Summary operation log"""
    __tablename__ = "summary_logs"
    
    id = Column(SQL_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(String(100), nullable=False, index=True)
    batch_id = Column(SQL_UUID(as_uuid=True), unique=True, default=uuid.uuid4)
    message_count = Column(Integer, nullable=False)
    summary_content = Column(Text, nullable=False)
    tokens_used = Column(Integer, nullable=True)
    sent_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    trigger_type = Column(String(20), default="scheduled", nullable=True)  # scheduled, on_demand, file
    
    def __repr__(self):
        return f"<SummaryLog {self.conversation_id}>"


class ZaloConversation(Base):
    """Zalo conversation configuration"""
    __tablename__ = "zalo_conversations"
    
    id = Column(SQL_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=True)
    summary_enabled = Column(Boolean, default=True, nullable=False)
    schedule_times = Column(JSON, default=["11:00", "16:00", "21:00"], nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<ZaloConversation {self.conversation_id}>"
