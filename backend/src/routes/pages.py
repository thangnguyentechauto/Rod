"""
Page management routes with RBAC
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
import logging

from src.db.database import get_db
from src.models import Page
from src.schemas.pages import (
    PageCreateRequest, PageUpdateConfigRequest, PageStatusUpdateRequest,
    PageResponse, PageListResponse, PageDetailResponse, PageStatsResponse
)
from src.schemas.auth import TokenData
from src.middlewares.auth import require_admin, require_viewer

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_model=PageListResponse)
async def list_pages(
    current_user: TokenData = Depends(require_viewer),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    status: str = Query(None),
    search: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of pages with pagination
    - Requires: viewer+ role
    - Filters: status, search by name
    """
    try:
        query = select(Page)
        
        if status:
            query = query.where(Page.status == status)
        
        if search:
            query = query.where(Page.name.icontains(search))
        
        # Get total count
        result = await db.execute(query)
        pages = result.scalars().all()
        total = len(pages)
        
        # Pagination
        offset = (page - 1) * per_page
        query = select(Page)
        if status:
            query = query.where(Page.status == status)
        if search:
            query = query.where(Page.name.icontains(search))
        
        result = await db.execute(
            query.offset(offset).limit(per_page)
        )
        paginated_pages = result.scalars().all()
        
        return PageListResponse(
            total=total,
            page=page,
            per_page=per_page,
            pages=[PageResponse.model_validate(p) for p in paginated_pages]
        )
    
    except Exception as e:
        logger.error(f"Error listing pages: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error listing pages"
        )


@router.post("/", response_model=PageResponse, status_code=status.HTTP_201_CREATED)
async def create_page(
    request: PageCreateRequest,
    current_user: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Create new Facebook page
    - Requires: admin role
    - Input: facebook_page_id, name, access_token
    """
    try:
        # Check if page already exists
        result = await db.execute(
            select(Page).where(Page.facebook_page_id == request.facebook_page_id)
        )
        existing = result.scalars().first()
        
        if existing:
            logger.warning(f"Page already exists: {request.facebook_page_id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Page already exists"
            )
        
        # Create new page
        new_page = Page(
            facebook_page_id=request.facebook_page_id,
            name=request.name,
            access_token=request.access_token,
            thumbnail_url=request.thumbnail_url,
            reup_config=request.reup_config.model_dump() if request.reup_config else None
        )
        
        db.add(new_page)
        await db.commit()
        await db.refresh(new_page)
        
        logger.info(f"Page created: {request.facebook_page_id} by {current_user.email}")
        
        return PageResponse.model_validate(new_page)
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error creating page: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating page"
        )


@router.get("/{page_id}", response_model=PageDetailResponse)
async def get_page(
    page_id: str,
    current_user: TokenData = Depends(require_viewer),
    db: AsyncSession = Depends(get_db)
):
    """
    Get page details with statistics
    - Requires: viewer+ role
    """
    try:
        # Convert page_id to UUID
        try:
            page_uuid = uuid.UUID(page_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid page ID format"
            )
        
        result = await db.execute(select(Page).where(Page.id == page_uuid))
        page = result.scalars().first()
        
        if not page:
            logger.warning(f"Page not found: {page_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Page not found"
            )
        
        # TODO: Fetch stats from analytics service
        stats = PageStatsResponse(
            page_id=page_id,
            period="month",
            reup_count=0,
            posted_count=0,
            failed_count=0
        )
        
        return PageDetailResponse(
            page=PageResponse.model_validate(page),
            stats=stats,
            reup_posts_count=0,
            total_engagement=0
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting page {page_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting page"
        )


@router.patch("/{page_id}/status", response_model=PageResponse)
async def toggle_page_status(
    page_id: str,
    request: PageStatusUpdateRequest,
    current_user: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Update page status (active/inactive)
    - Requires: admin role
    """
    try:
        try:
            page_uuid = uuid.UUID(page_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid page ID format"
            )
        
        result = await db.execute(select(Page).where(Page.id == page_uuid))
        page = result.scalars().first()
        
        if not page:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Page not found"
            )
        
        page.status = request.status.value
        await db.commit()
        await db.refresh(page)
        
        logger.info(f"Page status updated: {page_id} → {request.status} by {current_user.email}")
        
        return PageResponse.model_validate(page)
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating page status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating page status"
        )


@router.put("/{page_id}/config", response_model=PageResponse)
async def update_reup_config(
    page_id: str,
    request: PageUpdateConfigRequest,
    current_user: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Update page reup configuration
    - Requires: admin role
    """
    try:
        try:
            page_uuid = uuid.UUID(page_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid page ID format"
            )
        
        result = await db.execute(select(Page).where(Page.id == page_uuid))
        page = result.scalars().first()
        
        if not page:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Page not found"
            )
        
        # Update only provided fields
        if page.reup_config is None:
            page.reup_config = {}
        
        if request.enabled is not None:
            page.reup_config["enabled"] = request.enabled
        if request.schedule_time is not None:
            page.reup_config["schedule_time"] = request.schedule_time
        if request.append_source_link is not None:
            page.reup_config["append_source_link"] = request.append_source_link
        if request.auto_approve is not None:
            page.reup_config["auto_approve"] = request.auto_approve
        if request.min_engagement_threshold is not None:
            page.reup_config["min_engagement_threshold"] = request.min_engagement_threshold
        
        await db.commit()
        await db.refresh(page)
        
        logger.info(f"Page config updated: {page_id} by {current_user.email}")
        
        return PageResponse.model_validate(page)
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating page config: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating page configuration"
        )


@router.get("/{page_id}/stats", response_model=PageStatsResponse)
async def get_page_stats(
    page_id: str,
    period: str = Query("month", regex="^(day|week|month)$"),
    current_user: TokenData = Depends(require_viewer),
    db: AsyncSession = Depends(get_db)
):
    """
    Get page statistics for given period
    - Requires: viewer+ role
    - Query params: period (day/week/month)
    """
    try:
        try:
            page_uuid = uuid.UUID(page_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid page ID format"
            )
        
        result = await db.execute(select(Page).where(Page.id == page_uuid))
        page = result.scalars().first()
        
        if not page:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Page not found"
            )
        
        # TODO: Fetch actual stats from analytics service
        stats = PageStatsResponse(
            page_id=page_id,
            period=period,
            reup_count=0,
            posted_count=0,
            failed_count=0,
            avg_engagement_rate=0.0,
            total_reach=0,
            total_impressions=0,
            data_points=[]
        )
        
        return stats
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting page stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting page statistics"
        )
