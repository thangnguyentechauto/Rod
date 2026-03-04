"""
Admin user management routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import logging
import uuid

from src.db.database import get_db
from src.models import User
from src.schemas.auth import TokenData, RoleEnum, UserResponse, MessageResponse
from src.services.user_service import UserService
from src.middlewares.auth import require_admin
from pydantic import BaseModel, Field
from typing import List
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()


class UserRoleUpdateRequest(BaseModel):
    """Request to update user role"""
    role: RoleEnum = Field(..., description="New user role")


class UserStatusUpdateRequest(BaseModel):
    """Request to update user status"""
    is_active: bool = Field(..., description="Active status")


class UserListResponse(BaseModel):
    """Paginated list of users"""
    total: int
    page: int
    per_page: int
    users: List[UserResponse]


@router.get("/", response_model=UserListResponse)
async def list_users(
    current_user: TokenData = Depends(require_admin),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    role: str = Query(None),
    active_only: bool = Query(True),
    search: str = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    List all users
    - Requires: admin role
    - Filters: role, active_only, search by email/name
    """
    try:
        query = select(User)
        
        if role:
            query = query.where(User.role == role)
        
        if active_only:
            query = query.where(User.is_active == True)
        
        if search:
            query = query.where(
                (User.email.icontains(search)) | (User.full_name.icontains(search))
            )
        
        # Get total count
        result = await db.execute(query)
        all_users = result.scalars().all()
        total = len(all_users)
        
        # Pagination
        offset = (page - 1) * per_page
        
        result = await db.execute(
            query.order_by(User.created_at.desc()).offset(offset).limit(per_page)
        )
        users = result.scalars().all()
        
        return UserListResponse(
            total=total,
            page=page,
            per_page=per_page,
            users=[UserResponse.model_validate(u) for u in users]
        )
    
    except Exception as e:
        logger.error(f"Error listing users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error listing users"
        )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    current_user: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user details by ID
    - Requires: admin role
    """
    try:
        user = await UserService.get_user_by_id(db, user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse.model_validate(user)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting user details"
        )


@router.patch("/{user_id}/role", response_model=UserResponse)
async def update_user_role(
    user_id: str,
    request: UserRoleUpdateRequest,
    current_user: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Update user role
    - Requires: admin role
    - Prevent demoting own admin account
    """
    try:
        # Prevent self-demotion from admin
        if user_id == current_user.sub and current_user.role == RoleEnum.ADMIN:
            if request.role != RoleEnum.ADMIN:
                logger.warning(f"Admin {current_user.email} attempted self-demotion")
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Cannot demote your own admin account"
                )
        
        user = await UserService.get_user_by_id(db, user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        user.role = request.role.value
        await db.commit()
        await db.refresh(user)
        
        logger.info(f"User role updated: {user.email} → {request.role} by {current_user.email}")
        
        return UserResponse.model_validate(user)
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating user role: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating user role"
        )


@router.patch("/{user_id}/status", response_model=UserResponse)
async def update_user_status(
    user_id: str,
    request: UserStatusUpdateRequest,
    current_user: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Update user active status
    - Requires: admin role
    - Prevent deactivating own account
    """
    try:
        # Prevent self-deactivation
        if user_id == current_user.sub and not request.is_active:
            logger.warning(f"User {current_user.email} attempted self-deactivation")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot deactivate your own account"
            )
        
        user = await UserService.get_user_by_id(db, user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        user.is_active = request.is_active
        await db.commit()
        await db.refresh(user)
        
        logger.info(f"User status updated: {user.email} → {'active' if request.is_active else 'inactive'} by {current_user.email}")
        
        return UserResponse.model_validate(user)
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating user status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating user status"
        )


@router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: str,
    current_user: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Deactivate user (soft delete)
    - Requires: admin role
    - Prevent deleting own account
    """
    try:
        # Prevent self-deletion
        if user_id == current_user.sub:
            logger.warning(f"User {current_user.email} attempted self-deletion")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete your own account"
            )
        
        user = await UserService.get_user_by_id(db, user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Soft delete: deactivate instead of removing
        await UserService.deactivate_user(db, user_id)
        
        logger.info(f"User deactivated: {user.email} by {current_user.email}")
        
        return MessageResponse(message="User deactivated successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error deleting user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting user"
        )


@router.get("/stats/overview", response_model=dict)
async def user_stats(
    current_user: TokenData = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user statistics overview
    - Requires: admin role
    """
    try:
        # Total users
        total_result = await db.execute(select(func.count(User.id)))
        total = total_result.scalar() or 0
        
        # Active users
        active_result = await db.execute(
            select(func.count(User.id)).where(User.is_active == True)
        )
        active = active_result.scalar() or 0
        
        # Users by role
        admin_result = await db.execute(
            select(func.count(User.id)).where(User.role == RoleEnum.ADMIN.value)
        )
        admins = admin_result.scalar() or 0
        
        editor_result = await db.execute(
            select(func.count(User.id)).where(User.role == RoleEnum.EDITOR.value)
        )
        editors = editor_result.scalar() or 0
        
        viewer_result = await db.execute(
            select(func.count(User.id)).where(User.role == RoleEnum.VIEWER.value)
        )
        viewers = viewer_result.scalar() or 0
        
        return {
            "total_users": total,
            "active_users": active,
            "inactive_users": total - active,
            "admins": admins,
            "editors": editors,
            "viewers": viewers
        }
    
    except Exception as e:
        logger.error(f"Error getting user stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting user statistics"
        )
