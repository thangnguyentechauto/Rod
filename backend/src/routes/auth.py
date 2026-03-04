"""
Updated authentication routes with JWT and RBAC
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from src.db.database import get_db
from src.schemas.auth import (
    UserLoginRequest,
    UserRegisterRequest,
    ChangePasswordRequest,
    LoginResponse,
    UserResponse,
    TokenResponse,
    MessageResponse,
    RoleEnum,
    TokenData
)
from src.services.user_service import UserService
from src.services.jwt_service import JWTService
from src.middlewares.auth import get_current_active_user
from src.models import User

logger = logging.getLogger(__name__)

router = APIRouter()


def user_to_response(user: User) -> UserResponse:
    """Convert User model to UserResponse schema"""
    return UserResponse(
        id=str(user.id),
        email=user.email,
        full_name=user.full_name,
        role=RoleEnum(user.role),
        is_active=user.is_active,
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.post("/register", response_model=LoginResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: UserRegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Register new user
    
    Args:
        request: Registration request with email, password, full_name
        db: Database session
        
    Returns:
        LoginResponse with user info and access token
        
    Raises:
        400: Email already exists
    """
    logger.info(f"Registration attempt for email: {request.email}")
    
    try:
        # Check if user already exists
        existing_user = await UserService.get_user_by_email(db, request.email)
        if existing_user:
            logger.warning(f"Registration failed: Email already registered {request.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create new user (default role: viewer)
        new_user = await UserService.create_user(
            session=db,
            email=request.email,
            password=request.password,
            full_name=request.full_name,
            role=RoleEnum.VIEWER
        )
        
        if not new_user:
            logger.error(f"Failed to create user: {request.email}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user"
            )
        
        # Generate tokens
        access_token, expires_in = JWTService.create_access_token(
            user_id=str(new_user.id),
            email=new_user.email,
            role=RoleEnum(new_user.role)
        )
        
        refresh_token = JWTService.create_refresh_token(
            user_id=str(new_user.id),
            email=new_user.email
        )
        
        logger.info(f"User registered successfully: {request.email}")
        
        return LoginResponse(
            user=user_to_response(new_user),
            token=TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=expires_in,
                refresh_token=refresh_token
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/login", response_model=LoginResponse)
async def login(
    request: UserLoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    User login
    
    Args:
        request: Login request with email and password
        db: Database session
        
    Returns:
        LoginResponse with user info and access token
        
    Raises:
        401: Invalid email or password
    """
    logger.info(f"Login attempt for email: {request.email}")
    
    try:
        # Authenticate user
        user = await UserService.authenticate_user(
            session=db,
            email=request.email,
            password=request.password
        )
        
        if not user:
            logger.warning(f"Login failed: Invalid credentials for {request.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Generate tokens
        access_token, expires_in = JWTService.create_access_token(
            user_id=str(user.id),
            email=user.email,
            role=RoleEnum(user.role)
        )
        
        refresh_token = JWTService.create_refresh_token(
            user_id=str(user.id),
            email=user.email
        )
        
        logger.info(f"User logged in successfully: {request.email}")
        
        return LoginResponse(
            user=user_to_response(user),
            token=TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=expires_in,
                refresh_token=refresh_token
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: TokenData = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user information
    
    Args:
        current_user: Current authenticated user from JWT
        db: Database session
        
    Returns:
        UserResponse with current user info
        
    Raises:
        404: User not found in database
    """
    try:
        user = await UserService.get_user_by_id(db, current_user.sub)
        
        if not user:
            logger.warning(f"Current user not found in database: {current_user.sub}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return user_to_response(user)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting current user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/logout", response_model=MessageResponse)
async def logout(
    current_user: TokenData = Depends(get_current_active_user)
):
    """
    User logout
    Note: JWT tokens are stateless, so logout just needs to return success
    Client should delete the token from localStorage
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Success message
    """
    logger.info(f"User logged out: {current_user.email}")
    return MessageResponse(message="Logged out successfully")


@router.post("/refresh-token", response_model=TokenResponse)
async def refresh_token(
    current_user: TokenData = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh access token using current validity
    
    Args:
        current_user: Current valid user from access token
        db: Database session
        
    Returns:
        TokenResponse with new access token
        
    Raises:
        404: User not found
        401: User is inactive
    """
    try:
        # Verify user still exists and is active
        user = await UserService.get_user_by_id(db, current_user.sub)
        
        if not user:
            logger.warning(f"User not found for token refresh: {current_user.sub}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        if not user.is_active:
            logger.warning(f"User is inactive for token refresh: {current_user.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is inactive"
            )
        
        # Generate new access token
        access_token, expires_in = JWTService.create_access_token(
            user_id=str(user.id),
            email=user.email,
            role=RoleEnum(user.role)
        )
        
        logger.info(f"Access token refreshed for user: {current_user.email}")
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=expires_in
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error refreshing token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    request: ChangePasswordRequest,
    current_user: TokenData = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Change user password
    
    Args:
        request: ChangePasswordRequest with current and new password
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Success message
        
    Raises:
        401: Current password is invalid
        500: Error changing password
    """
    try:
        success = await UserService.change_password(
            session=db,
            user_id=current_user.sub,
            current_password=request.current_password,
            new_password=request.new_password
        )
        
        if not success:
            logger.warning(f"Failed to change password for user: {current_user.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Current password is incorrect"
            )
        
        logger.info(f"Password changed for user: {current_user.email}")
        return MessageResponse(message="Password changed successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error changing password: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
