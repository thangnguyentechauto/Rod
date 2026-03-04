"""
Post management schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ReupPostStatus(str, Enum):
    """Reup post status"""
    PENDING = "pending"
    APPROVED = "approved"
    POSTED = "posted"
    REJECTED = "rejected"
    FAILED = "failed"


class PostApprovalRequest(BaseModel):
    """Request to approve a post"""
    hashtags: Optional[List[str]] = Field(None, description="Hashtags to append")
    scheduled_at: Optional[datetime] = Field(None, description="Schedule post for later")
    append_source: bool = Field(True, description="Append source link to post")


class PostRejectionRequest(BaseModel):
    """Request to reject a post"""
    reason: str = Field(..., min_length=1, description="Rejection reason")


class PostHashtagsRequest(BaseModel):
    """Request to update post hashtags"""
    hashtags: List[str] = Field(..., description="New hashtags")


class SourcePostResponse(BaseModel):
    """Source post response"""
    id: str
    page_id: str
    facebook_post_id: str
    content: Optional[str] = None
    media_urls: Optional[List[str]] = None
    original_likes: int = 0
    original_comments: int = 0
    original_shares: int = 0
    posted_at: datetime
    fetched_at: datetime
    
    class Config:
        from_attributes = True


class ReupPostResponse(BaseModel):
    """Reup post response"""
    id: str
    source_post_id: str
    page_id: str
    status: str
    hashtags: Optional[List[str]] = None
    append_source: bool = True
    facebook_post_id: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    posted_at: Optional[datetime] = None
    rejected_reason: Optional[str] = None
    retry_count: int = 0
    created_at: datetime
    
    class Config:
        from_attributes = True


class ReupPostDetailResponse(BaseModel):
    """Detailed reup post with source"""
    reup_post: ReupPostResponse
    source_post: SourcePostResponse


class PostListResponse(BaseModel):
    """Paginated list of posts"""
    total: int
    page: int
    per_page: int
    posts: List[ReupPostDetailResponse]


class PostStatsResponse(BaseModel):
    """Post statistics"""
    total_pending: int = 0
    total_approved: int = 0
    total_posted: int = 0
    total_rejected: int = 0
    total_failed: int = 0
    approval_rate: float = 0.0
    success_rate: float = 0.0
