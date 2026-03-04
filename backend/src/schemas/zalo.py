"""
Zalo integration schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class MessageType(str, Enum):
    """Message type"""
    TEXT = "text"
    FILE = "file"
    IMAGE = "image"


class SummaryTrigger(str, Enum):
    """Summary trigger type"""
    SCHEDULED = "scheduled"
    ON_DEMAND = "on_demand"
    FILE = "file"


class ZaloMessageResponse(BaseModel):
    """Zalo message response"""
    id: str
    conversation_id: str
    sender_id: Optional[str] = None
    sender_name: Optional[str] = None
    message_type: str
    content: Optional[str] = None
    file_url: Optional[str] = None
    file_type: Optional[str] = None
    summarized: bool = False
    received_at: datetime
    
    class Config:
        from_attributes = True


class ZaloConversationResponse(BaseModel):
    """Zalo conversation response"""
    id: str
    conversation_id: str
    name: Optional[str] = None
    summary_enabled: bool = True
    schedule_times: List[str]
    created_at: datetime
    unread_messages_count: Optional[int] = None
    last_message_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ConversationConfigUpdateRequest(BaseModel):
    """Request to update conversation config"""
    name: Optional[str] = None
    summary_enabled: Optional[bool] = None
    schedule_times: Optional[List[str]] = Field(None, description="List of HH:MM format times")


class SummaryLogResponse(BaseModel):
    """Summary operation log response"""
    id: str
    conversation_id: str
    batch_id: str
    message_count: int
    summary_content: str
    tokens_used: Optional[int] = None
    sent_at: datetime
    trigger_type: Optional[str] = None
    
    class Config:
        from_attributes = True


class ZaloConversationListResponse(BaseModel):
    """Paginated list of conversations"""
    total: int
    page: int
    per_page: int
    conversations: List[ZaloConversationResponse]


class UnsummarizedMessagesResponse(BaseModel):
    """Unsummarized messages in conversation"""
    conversation_id: str
    message_count: int
    messages: List[ZaloMessageResponse]


class SummaryTriggerRequest(BaseModel):
    """Request to manually trigger summary"""
    summary_type: Optional[str] = Field("conversation", description="Type of summary")


class SummaryTriggerResponse(BaseModel):
    """Response from summary trigger"""
    message: str
    batch_id: str
    conversation_id: str
    scheduled_for: Optional[datetime] = None


class SummaryLogsResponse(BaseModel):
    """Paginated summary logs"""
    total: int
    page: int
    per_page: int
    logs: List[SummaryLogResponse]


class ZaloStatsResponse(BaseModel):
    """Zalo statistics"""
    total_conversations: int = 0
    active_conversations: int = 0
    total_messages: int = 0
    unsummarized_messages: int = 0
    total_summaries: int = 0
    avg_summary_size: float = 0.0


class ZaloWebhookPayload(BaseModel):
    """Zalo webhook payload"""
    event_type: str
    conversation_id: Optional[str] = None
    message_id: Optional[str] = None
    sender_id: Optional[str] = None
    content: Optional[str] = None
    timestamp: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None
