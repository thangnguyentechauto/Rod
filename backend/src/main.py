"""
FastAPI Application Entry Point
"""
import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from src.config import settings
from src.db.database import engine, init_db
from src.celery_app import celery_app

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import routes
from src.routes import auth, pages, posts, dashboard, zalo, admin

# Database initialization
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting up FastAPI application...")
    try:
        await init_db()
        logger.info("✅ Database initialization complete")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down FastAPI application...")
    await engine.dispose()

# Create FastAPI app
app = FastAPI(
    title="Rod Platform API",
    description="Reup Post & AI Assistant Zalo",
    version="1.0.0",
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0", "environment": settings.NODE_ENV}

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(pages.router, prefix="/api/pages", tags=["pages"])
app.include_router(posts.router, prefix="/api/posts", tags=["posts"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(zalo.router, prefix="/api/zalo", tags=["zalo"])
app.include_router(admin.router, prefix="/api/admin/users", tags=["admin"])

# Webhook routes
app.include_router(zalo.webhook_router, prefix="/webhook", tags=["webhooks"])

# Root endpoint
@app.get("/")
async def root():
    return {
        "name": "Rod Platform API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
