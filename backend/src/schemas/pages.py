"""
Page management schemas
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class PageStatus(str, Enum):
    """Page status"""
    ACTIVE = "active"
    INACTIVE = "inactive"


class ReupConfig(BaseModel):
    """Reup configuration for a page"""
    enabled: bool = True
    schedule_time: Optional[str] = None
    append_source_link: bool = True
    auto_approve: bool = False
    min_engagement_threshold: int = 0


class PageCreateRequest(BaseModel):
    """Request to create a new page"""
    facebook_page_id: str = Field(..., min_length=1, description="Facebook page ID")
    name: str = Field(..., min_length=1, max_length=255, description="Page name")
    access_token: str = Field(..., description="Facebook page access token")
    thumbnail_url: Optional[str] = None
    reup_config: Optional[ReupConfig] = None


class PageUpdateConfigRequest(BaseModel):
    """Request to update page reup configuration"""
    enabled: Optional[bool] = None
    schedule_time: Optional[str] = None
    append_source_link: Optional[bool] = None
    auto_approve: Optional[bool] = None
    min_engagement_threshold: Optional[int] = None


class PageStatusUpdateRequest(BaseModel):
    """Request to update page status"""
    status: PageStatus


class PageResponse(BaseModel):
    """Page response schema"""
    id: str
    facebook_page_id: str
    name: str
    thumbnail_url: Optional[str] = None
    status: str
    reup_config: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PageListResponse(BaseModel):
    """Paginated list of pages"""
    total: int
    page: int
    per_page: int
    pages: List[PageResponse]


class PageStatsResponse(BaseModel):
    """Page statistics response"""
    page_id: str
    period: str  # "day", "week", "month"
    reup_count: int
    posted_count: int
    failed_count: int
    avg_engagement_rate: float = 0.0
    total_reach: int = 0
    total_impressions: int = 0
    data_points: List[Dict[str, Any]] = []


class PageDetailResponse(BaseModel):
    """Detailed page response with stats"""
    page: PageResponse
    stats: Optional[PageStatsResponse] = None
    reup_posts_count: int = 0
    total_engagement: int = 0
