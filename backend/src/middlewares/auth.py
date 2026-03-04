"""
RBAC (Role-Based Access Control) middleware and utilities
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from typing import Optional, Callable, List
import logging

from src.services.jwt_service import JWTService
from src.schemas.auth import RoleEnum, TokenData

logger = logging.getLogger(__name__)

# HTTP Bearer token scheme
security = HTTPBearer(description="Bearer token for API authentication")


async def get_current_user(
    credentials: HTTPAuthCredentials = Depends(security)
) -> TokenData:
    """
    Dependency to extract and validate the current user from JWT token
    
    Args:
        credentials: HTTP Bearer credentials
        
    Returns:
        TokenData object if valid
        
    Raises:
        HTTPException: 401 if token invalid or expired
    """
    token = credentials.credentials
    token_data = JWTService.verify_token(token)
    
    if not token_data:
        logger.warning("Invalid or expired token provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return token_data


async def get_current_active_user(
    current_user: TokenData = Depends(get_current_user)
) -> TokenData:
    """
    Dependency to get current active user
    (could add additional checks here, e.g., database)
    
    Args:
        current_user: Current user from JWT
        
    Returns:
        TokenData if user is active
    """
    return current_user


def require_role(required_roles: List[RoleEnum]) -> Callable:
    """
    Permission dependency factory for role-based access control
    
    Args:
        required_roles: List of roles allowed to access endpoint
        
    Returns:
        Dependency function
        
    Example:
        @app.post("/admin-only")
        async def admin_endpoint(user: TokenData = Depends(require_role([RoleEnum.ADMIN]))):
            return {"message": f"Hello {user.email}"}
    """
    async def check_role(
        current_user: TokenData = Depends(get_current_active_user)
    ) -> TokenData:
        if current_user.role not in required_roles:
            logger.warning(
                f"Access denied: user {current_user.email} with role {current_user.role} "
                f"tried to access resource requiring roles {[r.value for r in required_roles]}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in required_roles]}"
            )
        return current_user
    
    return check_role


async def require_admin(
    current_user: TokenData = Depends(require_role([RoleEnum.ADMIN]))
) -> TokenData:
    """Dependency for admin-only endpoints"""
    return current_user


async def require_editor(
    current_user: TokenData = Depends(require_role([RoleEnum.ADMIN, RoleEnum.EDITOR]))
) -> TokenData:
    """Dependency for editor+ endpoints (admin or editor)"""
    return current_user


async def require_viewer(
    current_user: TokenData = Depends(require_role([RoleEnum.ADMIN, RoleEnum.EDITOR, RoleEnum.VIEWER]))
) -> TokenData:
    """Dependency for viewer+ endpoints (any authenticated user)"""
    return current_user


# ========== OPTIONAL TOKEN DEPENDENCY ==========

async def get_optional_user(
    credentials: Optional[HTTPAuthCredentials] = Depends(
        HTTPBearer(auto_error=False)
    )
) -> Optional[TokenData]:
    """
    Dependency for optional authentication
    Returns None if no token provided, TokenData if valid token
    
    Args:
        credentials: Optional HTTP Bearer credentials
        
    Returns:
        TokenData if valid token, None otherwise
    """
    if not credentials:
        return None
    
    token_data = JWTService.verify_token(credentials.credentials)
    return token_data
