"""
JWT token generation and validation
"""
from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
from jwt import PyJWTError
import logging

from src.config import settings
from src.schemas.auth import TokenData, RoleEnum

logger = logging.getLogger(__name__)


class JWTService:
    """Service for JWT token management"""
    
    ALGORITHM = settings.JWT_ALGORITHM
    SECRET_KEY = settings.JWT_SECRET
    ACCESS_TOKEN_EXPIRE_HOURS = settings.JWT_EXPIRATION_HOURS
    
    @classmethod
    def create_access_token(
        cls,
        user_id: str,
        email: str,
        role: RoleEnum,
        expires_delta: Optional[timedelta] = None
    ) -> tuple[str, int]:
        """
        Create JWT access token
        
        Args:
            user_id: User ID (UUID)
            email: User email
            role: User role (admin, editor, viewer)
            expires_delta: Custom expiration time
            
        Returns:
            Tuple of (token, expires_in_seconds)
        """
        try:
            if expires_delta is None:
                expires_delta = timedelta(hours=cls.ACCESS_TOKEN_EXPIRE_HOURS)
            
            now = datetime.now(timezone.utc)
            expire = now + expires_delta
            
            payload = {
                "sub": user_id,
                "email": email,
                "role": role.value,
                "exp": int(expire.timestamp()),
                "iat": int(now.timestamp()),
                "type": "access"
            }
            
            encoded = jwt.encode(
                payload,
                cls.SECRET_KEY,
                algorithm=cls.ALGORITHM
            )
            
            expires_in = int(expires_delta.total_seconds())
            logger.info(f"Access token created for user {email}")
            return encoded, expires_in
        
        except Exception as e:
            logger.error(f"Error creating access token: {e}")
            raise
    
    @classmethod
    def create_refresh_token(
        cls,
        user_id: str,
        email: str,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create JWT refresh token (longer-lived)
        
        Args:
            user_id: User ID
            email: User email
            expires_delta: Custom expiration time (default: 7 days)
            
        Returns:
            Refresh token string
        """
        try:
            if expires_delta is None:
                expires_delta = timedelta(days=7)
            
            now = datetime.now(timezone.utc)
            expire = now + expires_delta
            
            payload = {
                "sub": user_id,
                "email": email,
                "exp": int(expire.timestamp()),
                "iat": int(now.timestamp()),
                "type": "refresh"
            }
            
            encoded = jwt.encode(
                payload,
                cls.SECRET_KEY,
                algorithm=cls.ALGORITHM
            )
            
            logger.info(f"Refresh token created for user {email}")
            return encoded
        
        except Exception as e:
            logger.error(f"Error creating refresh token: {e}")
            raise
    
    @classmethod
    def verify_token(cls, token: str) -> Optional[TokenData]:
        """
        Verify and decode JWT token
        
        Args:
            token: JWT token string
            
        Returns:
            TokenData if valid, None if invalid
        """
        try:
            payload = jwt.decode(
                token,
                cls.SECRET_KEY,
                algorithms=[cls.ALGORITHM]
            )
            
            # Validate required fields
            user_id = payload.get("sub")
            email = payload.get("email")
            role = payload.get("role")
            exp = payload.get("exp")
            iat = payload.get("iat")
            token_type = payload.get("type", "access")
            
            if not all([user_id, email, role, exp, iat]):
                logger.warning("Token missing required fields")
                return None
            
            # Convert role string to enum
            try:
                role_enum = RoleEnum(role)
            except ValueError:
                logger.warning(f"Invalid role in token: {role}")
                return None
            
            token_data = TokenData(
                sub=user_id,
                email=email,
                role=role_enum,
                exp=exp,
                iat=iat,
                type=token_type
            )
            
            logger.debug(f"Token verified for user {email}")
            return token_data
        
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            return None
        except PyJWTError as e:
            logger.warning(f"Token verification failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error verifying token: {e}")
            return None
    
    @classmethod
    def decode_token_silent(cls, token: str) -> Optional[dict]:
        """
        Decode token without verification (for debugging)
        Use only for logging/debugging, never for authentication!
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded payload dict or None
        """
        try:
            payload = jwt.decode(
                token,
                cls.SECRET_KEY,
                algorithms=[cls.ALGORITHM],
                options={"verify_signature": False}
            )
            return payload
        except Exception as e:
            logger.debug(f"Error decoding token: {e}")
            return None
    
    @classmethod
    def refresh_access_token(
        cls,
        refresh_token: str
    ) -> Optional[tuple[str, int]]:
        """
        Generate new access token from refresh token
        
        Args:
            refresh_token: Valid refresh token
            
        Returns:
            Tuple of (new_access_token, expires_in) or None if refresh token invalid
        """
        try:
            token_data = cls.verify_token(refresh_token)
            
            if not token_data or token_data.type != "refresh":
                logger.warning("Invalid or non-refresh token provided")
                return None
            
            # Create new access token
            new_token, expires_in = cls.create_access_token(
                user_id=token_data.sub,
                email=token_data.email,
                role=token_data.role
            )
            
            logger.info(f"Access token refreshed for user {token_data.email}")
            return new_token, expires_in
        
        except Exception as e:
            logger.error(f"Error refreshing token: {e}")
            return None
