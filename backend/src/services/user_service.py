"""
User service for user management operations
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import logging
import uuid

from src.models import User
from src.utils.password import hash_password, verify_password, needs_rehash
from src.schemas.auth import RoleEnum

logger = logging.getLogger(__name__)


class UserService:
    """Service for user management"""
    
    @staticmethod
    async def get_user_by_email(session: AsyncSession, email: str) -> Optional[User]:
        """Get user by email"""
        try:
            result = await session.execute(
                select(User).where(User.email == email)
            )
            user = result.scalars().first()
            return user
        except Exception as e:
            logger.error(f"Error getting user by email: {e}")
            return None
    
    @staticmethod
    async def get_user_by_id(session: AsyncSession, user_id: str) -> Optional[User]:
        """Get user by ID"""
        try:
            result = await session.execute(
                select(User).where(User.id == uuid.UUID(user_id))
            )
            user = result.scalars().first()
            return user
        except Exception as e:
            logger.error(f"Error getting user by ID: {e}")
            return None
    
    @staticmethod
    async def create_user(
        session: AsyncSession,
        email: str,
        password: str,
        full_name: Optional[str] = None,
        role: RoleEnum = RoleEnum.VIEWER
    ) -> Optional[User]:
        """
        Create new user
        
        Args:
            session: Database session
            email: User email (must be unique)
            password: Plain text password (will be hashed)
            full_name: User full name
            role: User role (default: viewer)
            
        Returns:
            Created User object or None if error
        """
        try:
            # Check if user already exists
            existing = await UserService.get_user_by_email(session, email)
            if existing:
                logger.warning(f"User with email {email} already exists")
                return None
            
            # Hash password
            hashed_password = hash_password(password)
            
            # Create user
            new_user = User(
                email=email,
                hashed_password=hashed_password,
                full_name=full_name,
                role=role.value if isinstance(role, RoleEnum) else role,
                is_active=True
            )
            
            session.add(new_user)
            await session.commit()
            await session.refresh(new_user)
            
            logger.info(f"User created: {email}")
            return new_user
        
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            await session.rollback()
            return None
    
    @staticmethod
    async def authenticate_user(
        session: AsyncSession,
        email: str,
        password: str
    ) -> Optional[User]:
        """
        Authenticate user by email and password
        
        Args:
            session: Database session
            email: User email
            password: Plain text password
            
        Returns:
            User object if credentials valid, None otherwise
        """
        try:
            user = await UserService.get_user_by_email(session, email)
            
            if not user:
                logger.debug(f"User not found: {email}")
                return None
            
            if not user.is_active:
                logger.warning(f"User account is inactive: {email}")
                return None
            
            # Verify password
            if not verify_password(password, user.hashed_password):
                logger.warning(f"Invalid password for user: {email}")
                return None
            
            # Check if password needs rehashing (e.g., bcrypt rounds increased)
            if needs_rehash(user.hashed_password):
                logger.info(f"Rehashing password for user: {email}")
                user.hashed_password = hash_password(password)
                await session.commit()
            
            logger.info(f"User authenticated: {email}")
            return user
        
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return None
    
    @staticmethod
    async def update_user(
        session: AsyncSession,
        user_id: str,
        full_name: Optional[str] = None,
        password: Optional[str] = None
    ) -> Optional[User]:
        """
        Update user profile
        
        Args:
            session: Database session
            user_id: User ID
            full_name: New full name
            password: New password (plain text)
            
        Returns:
            Updated User object or None
        """
        try:
            user = await UserService.get_user_by_id(session, user_id)
            
            if not user:
                logger.warning(f"User not found: {user_id}")
                return None
            
            if full_name:
                user.full_name = full_name
            
            if password:
                user.hashed_password = hash_password(password)
            
            await session.commit()
            await session.refresh(user)
            
            logger.info(f"User updated: {user_id}")
            return user
        
        except Exception as e:
            logger.error(f"Error updating user: {e}")
            await session.rollback()
            return None
    
    @staticmethod
    async def deactivate_user(session: AsyncSession, user_id: str) -> bool:
        """
        Deactivate user account
        
        Args:
            session: Database session
            user_id: User ID
            
        Returns:
            True if successful, False otherwise
        """
        try:
            user = await UserService.get_user_by_id(session, user_id)
            
            if not user:
                logger.warning(f"User not found: {user_id}")
                return False
            
            user.is_active = False
            await session.commit()
            
            logger.info(f"User deactivated: {user_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error deactivating user: {e}")
            await session.rollback()
            return False
    
    @staticmethod
    async def change_password(
        session: AsyncSession,
        user_id: str,
        current_password: str,
        new_password: str
    ) -> bool:
        """
        Change user password
        
        Args:
            session: Database session
            user_id: User ID
            current_password: Current password (for verification)
            new_password: New password
            
        Returns:
            True if successful, False otherwise
        """
        try:
            user = await UserService.get_user_by_id(session, user_id)
            
            if not user:
                logger.warning(f"User not found: {user_id}")
                return False
            
            # Verify current password
            if not verify_password(current_password, user.hashed_password):
                logger.warning(f"Invalid current password for user: {user_id}")
                return False
            
            # Update password
            user.hashed_password = hash_password(new_password)
            await session.commit()
            
            logger.info(f"Password changed for user: {user_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error changing password: {e}")
            await session.rollback()
            return False
