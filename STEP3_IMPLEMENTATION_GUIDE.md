# Step 3 Implementation Guide: Authentication System

## Overview
This guide explains how to use the authentication system implemented in Rod Platform.

## Quick Start

### 1. User Registration
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123",
    "full_name": "John Doe"
  }'
```

Response:
```json
{
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "viewer",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00",
    "updated_at": "2024-01-15T10:30:00"
  },
  "token": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "token_type": "bearer",
    "expires_in": 86400,
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

### 2. User Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123"
  }'
```

### 3. Get Current User Info
```bash
curl -X GET http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer {access_token}"
```

### 4. Refresh Access Token
```bash
curl -X POST http://localhost:8000/api/auth/refresh-token \
  -H "Authorization: Bearer {refresh_token}"
```

### 5. Change Password
```bash
curl -X POST http://localhost:8000/api/auth/change-password \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {access_token}" \
  -d '{
    "current_password": "OldPassword123",
    "new_password": "NewPassword456"
  }'
```

### 6. Logout
```bash
curl -X POST http://localhost:8000/api/auth/logout \
  -H "Authorization: Bearer {access_token}"
```

## Using in Frontend (React/Next.js)

### Store Token
```typescript
// After login, store token in localStorage
const token = loginResponse.token.access_token;
localStorage.setItem('access_token', token);
```

### Make Authenticated Requests
```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api'
});

// Add auth interceptor
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Use in components
const { data: user } = await api.get('/auth/me');
```

### Handle Token Refresh
```typescript
// Add response interceptor for 401 errors
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      const refreshToken = localStorage.getItem('refresh_token');
      try {
        const response = await api.post(
          '/auth/refresh-token',
          {},
          { headers: { Authorization: `Bearer ${refreshToken}` } }
        );
        
        const newAccessToken = response.data.access_token;
        localStorage.setItem('access_token', newAccessToken);
        
        // Retry original request
        error.config.headers.Authorization = `Bearer ${newAccessToken}`;
        return api(error.config);
      } catch {
        // Redirect to login
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);
```

## Using Authentication in Routes

### Require Authentication
```python
from fastapi import APIRouter, Depends
from src.middlewares.auth import get_current_active_user
from src.schemas.auth import TokenData

router = APIRouter()

@router.get("/profile")
async def get_profile(current_user: TokenData = Depends(get_current_active_user)):
    return {
        "user_id": current_user.sub,
        "email": current_user.email,
        "role": current_user.role
    }
```

### Require Specific Role
```python
from src.middlewares.auth import require_admin, require_editor

@router.post("/admin-only")
async def admin_endpoint(current_user: TokenData = Depends(require_admin)):
    return {"message": "Admin access granted"}

@router.post("/editor-only")
async def editor_endpoint(current_user: TokenData = Depends(require_editor)):
    return {"message": "Editor+ access granted"}
```

### Optional Authentication
```python
from src.middlewares.auth import get_optional_user
from typing import Optional
from src.schemas.auth import TokenData

@router.get("/public")
async def public_endpoint(current_user: Optional[TokenData] = Depends(get_optional_user)):
    if current_user:
        return {"message": f"Hello {current_user.email}"}
    return {"message": "Hello guest"}
```

## Role Hierarchy

1. **Viewer** (Default)
   - Read-only access
   - View posts and analytics
   - Cannot post or edit

2. **Editor**
   - Create and edit posts
   - Approve/reject posts
   - View analytics
   - Cannot manage users or settings

3. **Admin**
   - Full access
   - Manage users and roles
   - System configuration
   - Access logs and audits

## Password Requirements

Passwords must:
- Minimum 8 characters (can be increased in UserRegisterRequest schema)
- Contain mix of upper and lowercase letters (recommended)
- Contain numbers and special characters (recommended)

Enforce in frontend:
```typescript
const validatePassword = (password: string): boolean => {
  return password.length >= 8 &&
    /[A-Z]/.test(password) &&
    /[a-z]/.test(password) &&
    /[0-9]/.test(password);
};
```

## Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run all auth tests
pytest backend/tests/test_auth.py -v

# Run specific test
pytest backend/tests/test_auth.py::test_login_endpoint -v

# Run with coverage
pytest backend/tests/test_auth.py -v --cov=src
```

## Troubleshooting

### "Invalid or expired token" on /me
- Token may have expired (24 hours)
- Use refresh-token endpoint to get new access token
- Or login again to get new tokens

### "Email already registered" on register
- Email is already in database
- Use different email or login with existing account

### "Access denied. Required roles" on endpoint
- User role doesn't have permission
- Admin needs to change user role in database or via admin endpoint (Step 4)

### Password verification fails
- Ensure password is correct
- Check for extra spaces in password
- Use change-password if password is forgotten (requires old password)
- Future: Implement password reset via email (Step 4)

## Security Notes

1. **Always use HTTPS in production**
   - Tokens are Base64 encoded only, not encrypted
   - JWT_SECRET must be kept secure

2. **Token Storage**
   - Never store token in localStorage if handling sensitive data
   - Consider using httpOnly cookies for production (requires backend change)

3. **CORS Settings**
   - Currently allows localhost:3000 (frontend)
   - Update CORS_ORIGINS in .env for production URLs

4. **Password Reset**
   - Current system requires old password to change
   - Implement email verification for true password resets in Step 4

5. **Rate Limiting**
   - Implement on login endpoint to prevent brute force
   - TODO: Add rate limiting middleware in Step 4

## Database Considerations

User table indexes:
- Primary: id (UUID)
- Unique: email
- Created at: created_at (for user creation time analysis)

For production, consider:
- Backup of user credentials
- Encryption at rest
- Regular audits of user table
- Automatic cleanup of inactive users (30+ days)

## Next Steps (Step 4)

TODO:
1. Apply RBAC to other endpoints (pages, posts, dashboard, zalo)
2. Implement admin endpoints for user management
3. Add rate limiting to login for security
4. Add email verification for registration
5. Add password reset via email
6. Add IP-based login location tracking
7. Add 2FA/MFA support

