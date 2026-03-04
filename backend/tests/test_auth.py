"""
Authentication system tests
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
import asyncio

from src.main import app
from src.db.database import get_db, Base
from src.models import User
from src.services.jwt_service import JWTService
from src.services.user_service import UserService
from src.utils.password import hash_password
from src.schemas.auth import RoleEnum
import uuid


# Setup test database
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="function")
async def test_db():
    """Create a test database"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async def override_get_db():
        async with async_session() as session:
            yield session
    
    app.dependency_overrides[get_db] = override_get_db
    
    yield async_session
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest.fixture
def client():
    """Create a test client"""
    return TestClient(app)


# ========== PASSWORD UTILITIES TESTS ==========

def test_hash_password():
    """Test password hashing"""
    password = "Test@Password123"
    hashed = hash_password(password)
    
    # Hash should be different from password
    assert hashed != password
    
    # Hash should be a string
    assert isinstance(hashed, str)
    
    # Hash should contain bcrypt signature
    assert hashed.startswith("$2b$")


def test_verify_password():
    """Test password verification"""
    password = "Test@Password123"
    hashed = hash_password(password)
    
    # Correct password should verify
    assert verify_password(password, hashed)
    
    # Wrong password should not verify
    assert not verify_password("WrongPassword123", hashed)


def test_needs_rehash():
    """Test password rehash check"""
    password = "Test@Password123"
    hashed = hash_password(password)
    
    # Should not need rehash if rounds are sufficient
    # (depends on current settings, typically should return False)
    needs_rehash_result = needs_rehash(hashed)
    assert isinstance(needs_rehash_result, bool)


# ========== JWT SERVICE TESTS ==========

def test_create_access_token():
    """Test access token creation"""
    user_id = str(uuid.uuid4())
    email = "test@example.com"
    role = RoleEnum.VIEWER
    
    token, expires_in = JWTService.create_access_token(user_id, email, role)
    
    # Token should be a string
    assert isinstance(token, str)
    
    # Expires in should be positive integer (seconds)
    assert isinstance(expires_in, int)
    assert expires_in > 0
    
    # Token should have JWT format (3 parts separated by dots)
    assert token.count(".") == 2


def test_create_refresh_token():
    """Test refresh token creation"""
    user_id = str(uuid.uuid4())
    email = "test@example.com"
    
    token = JWTService.create_refresh_token(user_id, email)
    
    # Token should be a string
    assert isinstance(token, str)
    
    # Token should have JWT format
    assert token.count(".") == 2


def test_verify_token():
    """Test token verification"""
    user_id = str(uuid.uuid4())
    email = "test@example.com"
    role = RoleEnum.ADMIN
    
    token, _ = JWTService.create_access_token(user_id, email, role)
    
    # Verify the token
    token_data = JWTService.verify_token(token)
    
    # Should return TokenData
    assert token_data is not None
    assert token_data.sub == user_id
    assert token_data.email == email
    assert token_data.role == role
    assert token_data.type == "access"


def test_verify_invalid_token():
    """Test verification of invalid token"""
    invalid_token = "invalid.token.here"
    
    token_data = JWTService.verify_token(invalid_token)
    
    # Should return None for invalid token
    assert token_data is None


def test_verify_expired_token():
    """Test verification of expired token"""
    import jwt
    from src.config import settings
    from datetime import datetime, timedelta, timezone
    
    # Create an expired token
    past_time = datetime.now(timezone.utc) - timedelta(hours=25)
    payload = {
        "sub": str(uuid.uuid4()),
        "email": "test@example.com",
        "role": RoleEnum.VIEWER,
        "exp": past_time,
        "iat": datetime.now(timezone.utc),
        "type": "access"
    }
    
    expired_token = jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )
    
    token_data = JWTService.verify_token(expired_token)
    
    # Should return None for expired token
    assert token_data is None


def test_refresh_access_token():
    """Test token refresh"""
    user_id = str(uuid.uuid4())
    email = "test@example.com"
    role = RoleEnum.EDITOR
    
    # Create refresh token
    refresh_token = JWTService.create_refresh_token(user_id, email)
    
    # Refresh the token
    new_token = JWTService.refresh_access_token(refresh_token)
    
    # Should return new token
    assert new_token is not None
    assert new_token != refresh_token
    
    # New token should be valid
    token_data = JWTService.verify_token(new_token)
    assert token_data is not None
    assert token_data.sub == user_id
    assert token_data.email == email


# ========== USER SERVICE TESTS ==========

@pytest.mark.asyncio
async def test_create_user(test_db):
    """Test user creation"""
    async with test_db() as session:
        email = "newuser@example.com"
        password = "Test@Password123"
        full_name = "Test User"
        
        user = await UserService.create_user(
            session,
            email=email,
            password=password,
            full_name=full_name,
            role=RoleEnum.VIEWER
        )
        
        assert user is not None
        assert user.email == email
        assert user.full_name == full_name
        assert user.role == RoleEnum.VIEWER
        assert user.is_active is True
        
        # Password should be hashed
        assert user.hashed_password != password


@pytest.mark.asyncio
async def test_get_user_by_email(test_db):
    """Test get user by email"""
    async with test_db() as session:
        # Create test user
        email = "findme@example.com"
        user = await UserService.create_user(
            session,
            email=email,
            password="Test@Password123",
            full_name="Find Me",
            role=RoleEnum.VIEWER
        )
        
        # Get user by email
        found_user = await UserService.get_user_by_email(session, email)
        
        assert found_user is not None
        assert found_user.id == user.id
        assert found_user.email == email


@pytest.mark.asyncio
async def test_get_user_by_id(test_db):
    """Test get user by ID"""
    async with test_db() as session:
        # Create test user
        user = await UserService.create_user(
            session,
            email="byid@example.com",
            password="Test@Password123",
            full_name="By ID",
            role=RoleEnum.VIEWER
        )
        
        # Get user by ID
        found_user = await UserService.get_user_by_id(session, str(user.id))
        
        assert found_user is not None
        assert found_user.id == user.id


@pytest.mark.asyncio
async def test_authenticate_user(test_db):
    """Test user authentication"""
    async with test_db() as session:
        email = "auth@example.com"
        password = "Test@Password123"
        
        # Create user
        await UserService.create_user(
            session,
            email=email,
            password=password,
            full_name="Auth User",
            role=RoleEnum.VIEWER
        )
        
        # Authenticate with correct password
        user = await UserService.authenticate_user(session, email, password)
        assert user is not None
        assert user.email == email
        
        # Authenticate with wrong password
        wrong_user = await UserService.authenticate_user(session, email, "WrongPassword123")
        assert wrong_user is None


@pytest.mark.asyncio
async def test_change_password(test_db):
    """Test password change"""
    async with test_db() as session:
        email = "changepass@example.com"
        old_password = "OldPassword123"
        new_password = "NewPassword456"
        
        # Create user
        user = await UserService.create_user(
            session,
            email=email,
            password=old_password,
            full_name="Change Pass",
            role=RoleEnum.VIEWER
        )
        
        # Change password
        success = await UserService.change_password(
            session,
            str(user.id),
            old_password,
            new_password
        )
        
        assert success is True
        
        # Old password should not work
        auth_old = await UserService.authenticate_user(session, email, old_password)
        assert auth_old is None
        
        # New password should work
        auth_new = await UserService.authenticate_user(session, email, new_password)
        assert auth_new is not None


# ========== INTEGRATION TESTS ==========

@pytest.mark.asyncio
async def test_register_endpoint(test_db, client):
    """Test user registration endpoint"""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "Test@Password123",
            "full_name": "New User"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert "user" in data
    assert data["user"]["email"] == "newuser@example.com"
    assert "token" in data
    assert "access_token" in data["token"]


@pytest.mark.asyncio
async def test_login_endpoint(test_db, client):
    """Test user login endpoint"""
    # First register
    client.post(
        "/api/auth/register",
        json={
            "email": "loginuser@example.com",
            "password": "Test@Password123",
            "full_name": "Login User"
        }
    )
    
    # Then login
    response = client.post(
        "/api/auth/login",
        json={
            "email": "loginuser@example.com",
            "password": "Test@Password123"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "user" in data
    assert "token" in data
    assert "access_token" in data["token"]


def test_login_invalid_credentials(client):
    """Test login with invalid credentials"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "WrongPassword123"
        }
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_endpoint(test_db, client):
    """Test get current user endpoint"""
    # Register and login
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "meuser@example.com",
            "password": "Test@Password123",
            "full_name": "Me User"
        }
    )
    
    access_token = register_response.json()["token"]["access_token"]
    
    # Get current user
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "meuser@example.com"


def test_me_endpoint_without_token(client):
    """Test get current user without token"""
    response = client.get("/api/auth/me")
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_logout_endpoint(test_db, client):
    """Test logout endpoint"""
    # Register and login
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "logoutuser@example.com",
            "password": "Test@Password123",
            "full_name": "Logout User"
        }
    )
    
    access_token = register_response.json()["token"]["access_token"]
    
    # Logout
    response = client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
