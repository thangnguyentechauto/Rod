"""
Post management routes with RBAC
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
import logging

from src.db.database import get_db
from src.models import ReupPost, SourcePost
from src.schemas.posts import (
    PostApprovalRequest, PostRejectionRequest, PostHashtagsRequest,
    ReupPostDetailResponse, PostListResponse, PostStatsResponse
)
from src.schemas.auth import TokenData
from src.middlewares.auth import require_viewer, require_editor

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_model=PostListResponse)
async def list_posts(
    current_user: TokenData = Depends(require_viewer),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    page_id: str = Query(None),
    status: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of posts with filtering and pagination
    - Requires: viewer+ role
    - Filters: page_id, status
    """
    try:
        query = select(ReupPost)
        
        if page_id:
            try:
                page_uuid = uuid.UUID(page_id)
                query = query.where(ReupPost.page_id == page_uuid)
            except ValueError:
                pass
        
        if status:
            query = query.where(ReupPost.status == status)
        
        # Get total count
        result = await db.execute(query)
        all_posts = result.scalars().all()
        total = len(all_posts)
        
        # Pagination
        offset = (page - 1) * per_page
        query = select(ReupPost)
        
        if page_id:
            try:
                page_uuid = uuid.UUID(page_id)
                query = query.where(ReupPost.page_id == page_uuid)
            except ValueError:
                pass
        
        if status:
            query = query.where(ReupPost.status == status)
        
        result = await db.execute(
            query.order_by(ReupPost.created_at.desc()).offset(offset).limit(per_page)
        )
        paginated_posts = result.scalars().all()
        
        # Build detail responses
        posts_detail = []
        for post in paginated_posts:
            source_result = await db.execute(
                select(SourcePost).where(SourcePost.id == post.source_post_id)
            )
            source = source_result.scalars().first()
            
            from src.schemas.posts import ReupPostResponse, SourcePostResponse
            posts_detail.append(
                ReupPostDetailResponse(
                    reup_post=ReupPostResponse.model_validate(post),
                    source_post=SourcePostResponse.model_validate(source) if source else None
                )
            )
        
        return PostListResponse(
            total=total,
            page=page,
            per_page=per_page,
            posts=posts_detail
        )
    
    except Exception as e:
        logger.error(f"Error listing posts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error listing posts"
        )


@router.get("/{post_id}", response_model=ReupPostDetailResponse)
async def get_post(
    post_id: str,
    current_user: TokenData = Depends(require_viewer),
    db: AsyncSession = Depends(get_db)
):
    """
    Get post details
    - Requires: viewer+ role
    """
    try:
        try:
            post_uuid = uuid.UUID(post_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid post ID format"
            )
        
        result = await db.execute(select(ReupPost).where(ReupPost.id == post_uuid))
        post = result.scalars().first()
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Get source post
        source_result = await db.execute(
            select(SourcePost).where(SourcePost.id == post.source_post_id)
        )
        source = source_result.scalars().first()
        
        from src.schemas.posts import ReupPostResponse, SourcePostResponse
        return ReupPostDetailResponse(
            reup_post=ReupPostResponse.model_validate(post),
            source_post=SourcePostResponse.model_validate(source) if source else None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting post {post_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting post"
        )


@router.patch("/{post_id}/approve", response_model=ReupPostDetailResponse)
async def approve_post(
    post_id: str,
    request: PostApprovalRequest,
    current_user: TokenData = Depends(require_editor),
    db: AsyncSession = Depends(get_db)
):
    """
    Approve and queue post for publishing
    - Requires: editor+ role
    """
    try:
        try:
            post_uuid = uuid.UUID(post_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid post ID format"
            )
        
        result = await db.execute(select(ReupPost).where(ReupPost.id == post_uuid))
        post = result.scalars().first()
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Check if already approved
        if post.status != "pending":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Post is already {post.status}"
            )
        
        # Update post
        post.status = "approved"
        post.hashtags = request.hashtags
        post.scheduled_at = request.scheduled_at
        post.append_source = request.append_source
        
        await db.commit()
        await db.refresh(post)
        
        # Get source post
        source_result = await db.execute(
            select(SourcePost).where(SourcePost.id == post.source_post_id)
        )
        source = source_result.scalars().first()
        
        logger.info(f"Post approved: {post_id} by {current_user.email}")
        
        from src.schemas.posts import ReupPostResponse, SourcePostResponse
        return ReupPostDetailResponse(
            reup_post=ReupPostResponse.model_validate(post),
            source_post=SourcePostResponse.model_validate(source) if source else None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error approving post: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error approving post"
        )


@router.patch("/{post_id}/reject", response_model=ReupPostDetailResponse)
async def reject_post(
    post_id: str,
    request: PostRejectionRequest,
    current_user: TokenData = Depends(require_editor),
    db: AsyncSession = Depends(get_db)
):
    """
    Reject post
    - Requires: editor+ role
    """
    try:
        try:
            post_uuid = uuid.UUID(post_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid post ID format"
            )
        
        result = await db.execute(select(ReupPost).where(ReupPost.id == post_uuid))
        post = result.scalars().first()
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Check if can be rejected
        if post.status not in ["pending", "approved"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot reject post with status {post.status}"
            )
        
        # Update post
        post.status = "rejected"
        post.rejected_reason = request.reason
        
        await db.commit()
        await db.refresh(post)
        
        # Get source post
        source_result = await db.execute(
            select(SourcePost).where(SourcePost.id == post.source_post_id)
        )
        source = source_result.scalars().first()
        
        logger.info(f"Post rejected: {post_id} by {current_user.email}")
        
        from src.schemas.posts import ReupPostResponse, SourcePostResponse
        return ReupPostDetailResponse(
            reup_post=ReupPostResponse.model_validate(post),
            source_post=SourcePostResponse.model_validate(source) if source else None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error rejecting post: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error rejecting post"
        )


@router.patch("/{post_id}/hashtags", response_model=ReupPostDetailResponse)
async def update_post_hashtags(
    post_id: str,
    request: PostHashtagsRequest,
    current_user: TokenData = Depends(require_editor),
    db: AsyncSession = Depends(get_db)
):
    """
    Update hashtags for post
    - Requires: editor+ role
    """
    try:
        try:
            post_uuid = uuid.UUID(post_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid post ID format"
            )
        
        result = await db.execute(select(ReupPost).where(ReupPost.id == post_uuid))
        post = result.scalars().first()
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Update hashtags
        post.hashtags = request.hashtags
        await db.commit()
        await db.refresh(post)
        
        # Get source post
        source_result = await db.execute(
            select(SourcePost).where(SourcePost.id == post.source_post_id)
        )
        source = source_result.scalars().first()
        
        logger.info(f"Post hashtags updated: {post_id} by {current_user.email}")
        
        from src.schemas.posts import ReupPostResponse, SourcePostResponse
        return ReupPostDetailResponse(
            reup_post=ReupPostResponse.model_validate(post),
            source_post=SourcePostResponse.model_validate(source) if source else None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating hashtags: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating post hashtags"
        )
