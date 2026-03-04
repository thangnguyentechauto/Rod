"""
Configuration settings for the application
Using Pydantic settings for environment variable management
"""
from typing import List
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App Configuration
    APP_NAME: str = "Rod Platform"
    DEBUG: bool = False
    NODE_ENV: str = "development"
    
    # Server
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:3001",
        "http://frontend:3000",
    ]
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Database
    DATABASE_URL: str = "postgresql://rod_user:rod_password@postgres:5432/rod_db"
    
    # Redis
    REDIS_URL: str = "redis://redis:6379/0"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/1"
    
    # JWT & Security
    JWT_SECRET: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    ENCRYPTION_KEY: str = ""
    
    # Facebook Integration
    FACEBOOK_APP_ID: str = ""
    FACEBOOK_APP_SECRET: str = ""
    FACEBOOK_VERIFY_TOKEN: str = ""
    FACEBOOK_GRAPH_API_VERSION: str = "v19.0"
    FACEBOOK_API_TIMEOUT: int = 30
    
    # Zalo Integration
    ZALO_APP_ID: str = ""
    ZALO_APP_SECRET: str = ""
    ZALO_OA_ACCESS_TOKEN: str = ""
    ZALO_API_TIMEOUT: int = 30
    
    # OpenAI/LLM
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_MAX_TOKENS_PER_DAY: int = 500000
    OPENAI_MAX_TOKENS_PER_REQUEST: int = 4000
    OPENAI_API_TIMEOUT: int = 30
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    
    # Features
    AUTO_REUP_ENABLED: bool = True
    SUMMARY_ENABLED: bool = True
    WORKER_POLL_INTERVAL_SECONDS: int = 300  # 5 minutes
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
