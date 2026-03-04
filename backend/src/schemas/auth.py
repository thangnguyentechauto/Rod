"""
Authentication schemas and request/response models
Using Pydantic for data validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class RoleEnum(str, Enum):
    """User roles for RBAC"""
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


# ========== REQUEST SCHEMAS ==========

class UserLoginRequest(BaseModel):
    """Login request schema"""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password (min 8 chars)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "secure_password_123"
            }
        }


class UserRegisterRequest(BaseModel):
    """User registration request schema"""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="Password (min 8 chars)")
    full_name: str = Field(..., min_length=2, max_length=255, description="Full name")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "secure_password_123",
                "full_name": "John Doe"
            }
        }


class UserUpdateRequest(BaseModel):
    """Update user profile"""
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    password: Optional[str] = Field(None, min_length=8)
    
    class Config:
        json_schema_extra = {
            "example": {
                "full_name": "Jane Doe",
                "password": "new_secure_password_123"
            }
        }


class ChangePasswordRequest(BaseModel):
    """Change password request"""
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password (min 8 chars)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "current_password": "old_password_123",
                "new_password": "new_password_456"
            }
        }


# ========== RESPONSE SCHEMAS ==========

class TokenResponse(BaseModel):
    """Token response schema"""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type (usually 'bearer')")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    refresh_token: Optional[str] = Field(None, description="Refresh token for renewing access token")
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 86400,
                "refresh_token": "optional_refresh_token"
            }
        }


class UserResponse(BaseModel):
    """User response schema (without sensitive fields)"""
    id: str = Field(..., description="User ID (UUID)")
    email: str = Field(..., description="User email")
    full_name: Optional[str] = Field(None, description="User full name")
    role: RoleEnum = Field(..., description="User role (admin, editor, viewer)")
    is_active: bool = Field(default=True, description="Is user active")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "user@example.com",
                "full_name": "John Doe",
                "role": "editor",
                "is_active": True,
                "created_at": "2026-03-04T10:00:00Z",
                "updated_at": "2026-03-04T12:30:00Z"
            }
        }


class LoginResponse(BaseModel):
    """Login response with user info and token"""
    user: UserResponse = Field(..., description="User information")
    token: TokenResponse = Field(..., description="Authentication token")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user": {
                    "id": "550e8400-e29b-41d4-a716-446655440000",
                    "email": "user@example.com",
                    "full_name": "John Doe",
                    "role": "editor"
                },
                "token": {
                    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "token_type": "bearer",
                    "expires_in": 86400
                }
            }
        }


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str = Field(..., description="Response message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Operation successful"
            }
        }


# ========== JWT PAYLOAD SCHEMAS ==========

class TokenData(BaseModel):
    """JWT token payload data"""
    sub: str = Field(..., description="Subject (user ID)")
    email: str = Field(..., description="User email")
    role: RoleEnum = Field(..., description="User role")
    exp: int = Field(..., description="Expiration time (Unix timestamp)")
    iat: int = Field(..., description="Issued at time (Unix timestamp)")
    type: str = Field(default="access", description="Token type (access or refresh)")
