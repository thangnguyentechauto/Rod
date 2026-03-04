"""
Dashboard schemas
"""
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime


class MetricCard(BaseModel):
    """Single metric card for dashboard"""
    label: str
    value: int | float
    change_percent: Optional[float] = None
    trend: Optional[str] = None  # "up", "down", "stable"
    unit: Optional[str] = None


class DashboardSummaryResponse(BaseModel):
    """Dashboard summary metrics"""
    total_pages: int = 0
    total_posts_pending: int = 0
    total_posts_posted: int = 0
    total_reach: int = 0
    total_engagement: int = 0
    total_conversations: int = 0
    unsummarized_messages: int = 0
    avg_engagement_rate: float = 0.0
    cards: List[MetricCard] = []


class ChartDataPoint(BaseModel):
    """Single data point for charts"""
    date: str
    value: int | float
    label: Optional[str] = None


class ChartResponse(BaseModel):
    """Chart data response"""
    title: str
    period: str  # "day", "week", "month"
    data_points: List[ChartDataPoint]
    total: int | float = 0
    trend: Optional[float] = None


class PostsChartResponse(ChartResponse):
    """Posts chart data"""
    posted: int = 0
    pending: int = 0
    rejected: int = 0
    failed: int = 0


class EngagementChartResponse(ChartResponse):
    """Engagement chart data (likes, comments, shares)"""
    likes: List[ChartDataPoint] = []
    comments: List[ChartDataPoint] = []
    shares: List[ChartDataPoint] = []


class TopPostResponse(BaseModel):
    """Top post by engagement"""
    post_id: str
    page_id: str
    content: Optional[str] = None
    facebook_post_id: Optional[str] = None
    engagement_score: int | float
    likes: int = 0
    comments: int = 0
    shares: int = 0
    reach: int = 0


class TopPostsResponse(BaseModel):
    """List of top posts"""
    period: str
    posts: List[TopPostResponse]


class DashboardResponse(BaseModel):
    """Complete dashboard data"""
    summary: DashboardSummaryResponse
    posts_chart: Optional[PostsChartResponse] = None
    engagement_chart: Optional[EngagementChartResponse] = None
    top_posts: Optional[TopPostsResponse] = None
