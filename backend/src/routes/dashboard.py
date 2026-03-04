"""
Dashboard routes with RBAC
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import logging

from src.db.database import get_db
from src.models import Page, ReupPost, ZaloConversation, ZaloMessage
from src.schemas.dashboard import (
    DashboardSummaryResponse, PostsChartResponse, EngagementChartResponse,
    TopPostsResponse, DashboardResponse, MetricCard, ChartDataPoint
)
from src.schemas.auth import TokenData
from src.middlewares.auth import require_viewer

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/summary", response_model=DashboardSummaryResponse)
async def dashboard_summary(
    current_user: TokenData = Depends(require_viewer),
    db: AsyncSession = Depends(get_db)
):
    """
    Get dashboard summary metrics
    - Requires: viewer+ role
    """
    try:
        # Count pages
        pages_result = await db.execute(select(func.count(Page.id)))
        total_pages = pages_result.scalar() or 0
        
        # Count posts by status
        pending_result = await db.execute(
            select(func.count(ReupPost.id)).where(ReupPost.status == "pending")
        )
        posts_pending = pending_result.scalar() or 0
        
        posted_result = await db.execute(
            select(func.count(ReupPost.id)).where(ReupPost.status == "posted")
        )
        posts_posted = posted_result.scalar() or 0
        
        # Count conversations
        conv_result = await db.execute(select(func.count(ZaloConversation.id)))
        total_conversations = conv_result.scalar() or 0
        
        # Count unsummarized messages
        unsumm_result = await db.execute(
            select(func.count(ZaloMessage.id)).where(ZaloMessage.summarized == False)
        )
        unsummarized = unsumm_result.scalar() or 0
        
        return DashboardSummaryResponse(
            total_pages=total_pages,
            total_posts_pending=posts_pending,
            total_posts_posted=posts_posted,
            total_reach=0,  # TODO: Calculate from stats
            total_engagement=0,  # TODO: Calculate from stats
            total_conversations=total_conversations,
            unsummarized_messages=unsummarized,
            avg_engagement_rate=0.0,
            cards=[
                MetricCard(label="Total Pages", value=total_pages),
                MetricCard(label="Pending Posts", value=posts_pending),
                MetricCard(label="Posted", value=posts_posted),
                MetricCard(label="Conversations", value=total_conversations),
            ]
        )
    
    except Exception as e:
        logger.error(f"Error getting dashboard summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting dashboard summary"
        )


@router.get("/chart/posts", response_model=PostsChartResponse)
async def chart_posts_data(
    period: str = Query("month", regex="^(day|week|month)$"),
    current_user: TokenData = Depends(require_viewer),
    db: AsyncSession = Depends(get_db)
):
    """
    Get posts chart data for given period
    - Requires: viewer+ role
    - Query: period (day/week/month)
    """
    try:
        # Count posts by status
        pending_result = await db.execute(
            select(func.count(ReupPost.id)).where(ReupPost.status == "pending")
        )
        pending = pending_result.scalar() or 0
        
        posted_result = await db.execute(
            select(func.count(ReupPost.id)).where(ReupPost.status == "posted")
        )
        posted = posted_result.scalar() or 0
        
        rejected_result = await db.execute(
            select(func.count(ReupPost.id)).where(ReupPost.status == "rejected")
        )
        rejected = rejected_result.scalar() or 0
        
        failed_result = await db.execute(
            select(func.count(ReupPost.id)).where(ReupPost.status == "failed")
        )
        failed = failed_result.scalar() or 0
        
        return PostsChartResponse(
            title=f"Posts - {period.capitalize()}",
            period=period,
            total=pending + posted + rejected + failed,
            data_points=[
                ChartDataPoint(date="Today", value=posted, label="Posted"),
                ChartDataPoint(date="Pending", value=pending, label="Pending"),
                ChartDataPoint(date="Rejected", value=rejected, label="Rejected"),
                ChartDataPoint(date="Failed", value=failed, label="Failed"),
            ],
            posted=posted,
            pending=pending,
            rejected=rejected,
            failed=failed
        )
    
    except Exception as e:
        logger.error(f"Error getting posts chart: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting posts chart data"
        )


@router.get("/chart/engagement", response_model=EngagementChartResponse)
async def chart_engagement_data(
    period: str = Query("month", regex="^(day|week|month)$"),
    current_user: TokenData = Depends(require_viewer),
    db: AsyncSession = Depends(get_db)
):
    """
    Get engagement chart data
    - Requires: viewer+ role
    - Query: period (day/week/month)
    """
    try:
        # TODO: Fetch actual engagement stats from analytics
        return EngagementChartResponse(
            title=f"Engagement - {period.capitalize()}",
            period=period,
            total=0,
            data_points=[],
            likes=[],
            comments=[],
            shares=[]
        )
    
    except Exception as e:
        logger.error(f"Error getting engagement chart: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting engagement chart data"
        )


@router.get("/top-posts", response_model=TopPostsResponse)
async def get_top_posts(
    period: str = Query("month", regex="^(day|week|month)$"),
    limit: int = Query(5, ge=1, le=20),
    current_user: TokenData = Depends(require_viewer),
    db: AsyncSession = Depends(get_db)
):
    """
    Get top posts by engagement
    - Requires: viewer+ role
    - Query: period (day/week/month), limit
    """
    try:
        # TODO: Fetch actual top posts with engagement data
        from src.schemas.dashboard import TopPostResponse
        
        return TopPostsResponse(
            period=period,
            posts=[]
        )
    
    except Exception as e:
        logger.error(f"Error getting top posts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting top posts"
        )
