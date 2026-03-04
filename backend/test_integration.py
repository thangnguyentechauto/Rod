#!/usr/bin/env python
"""
Integration test - Verify database models and migrations work together
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from src.db.database import AsyncSessionLocal, engine
from src.models import User, Page, SourcePost, ReupPost
from datetime import datetime, timezone
import logging
import uuid

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_user_creation():
    """Test creating and querying a user"""
    logger.info("\n🧪 Test 1: User Creation")
    
    try:
        async with AsyncSessionLocal() as session:
            # Create a test user
            test_user = User(
                email=f"test_{uuid.uuid4().hex[:8]}@example.com",
                hashed_password="hashed_password_test",
                full_name="Test User",
                role="admin"
            )
            session.add(test_user)
            await session.commit()
            await session.refresh(test_user)
            
            logger.info(f"✅ Created user: {test_user.email} (ID: {test_user.id})")
            return test_user.id
    
    except Exception as e:
        logger.error(f"❌ User creation failed: {e}")
        return None


async def test_page_creation(user_id: uuid.UUID = None):
    """Test creating and querying a page"""
    logger.info("\n🧪 Test 2: Page Creation")
    
    try:
        async with AsyncSessionLocal() as session:
            # Create a test page
            test_page = Page(
                facebook_page_id=f"123456789_{uuid.uuid4().hex[:6]}",
                name="Test Facebook Page",
                access_token="test_token_" + uuid.uuid4().hex[:16],
                thumbnail_url="https://example.com/image.jpg",
                status="active",
                reup_config={
                    "delay_minutes": 60,
                    "max_posts_per_day": 5,
                    "auto_approve": False
                }
            )
            session.add(test_page)
            await session.commit()
            await session.refresh(test_page)
            
            logger.info(f"✅ Created page: {test_page.name} (ID: {test_page.id})")
            return test_page.id
    
    except Exception as e:
        logger.error(f"❌ Page creation failed: {e}")
        return None


async def test_source_post_creation(page_id: uuid.UUID):
    """Test creating a source post"""
    logger.info("\n🧪 Test 3: Source Post Creation")
    
    try:
        async with AsyncSessionLocal() as session:
            # Create a test source post
            test_post = SourcePost(
                page_id=page_id,
                facebook_post_id=f"123456789_{uuid.uuid4().hex[:8]}_987654321",
                content="This is a test post content",
                media_urls=["https://example.com/image1.jpg", "https://example.com/image2.jpg"],
                original_likes=100,
                original_comments=25,
                original_shares=10,
                posted_at=datetime.now(timezone.utc)
            )
            session.add(test_post)
            await session.commit()
            await session.refresh(test_post)
            
            logger.info(f"✅ Created source post: {test_post.facebook_post_id[:20]}... (ID: {test_post.id})")
            return test_post.id
    
    except Exception as e:
        logger.error(f"❌ Source post creation failed: {e}")
        return None


async def test_reup_post_creation(source_post_id: uuid.UUID, page_id: uuid.UUID):
    """Test creating a reup post"""
    logger.info("\n🧪 Test 4: Reup Post Creation")
    
    try:
        async with AsyncSessionLocal() as session:
            # Create a test reup post
            test_reup = ReupPost(
                source_post_id=source_post_id,
                page_id=page_id,
                status="pending",
                hashtags=["#test", "#demo", "#automation"],
                append_source=True
            )
            session.add(test_reup)
            await session.commit()
            await session.refresh(test_reup)
            
            logger.info(f"✅ Created reup post: {test_reup.status} (ID: {test_reup.id})")
            return test_reup.id
    
    except Exception as e:
        logger.error(f"❌ Reup post creation failed: {e}")
        return None


async def test_query_relationships():
    """Test querying with relationships"""
    logger.info("\n🧪 Test 5: Query Relationships")
    
    try:
        async with AsyncSessionLocal() as session:
            # Query a page and its posts
            from sqlalchemy.orm import selectinload
            
            result = await session.execute(select(Page).limit(1))
            page = result.scalars().first()
            
            if page:
                logger.info(f"✅ Found page: {page.name}")
                # Count associated posts
                posts_result = await session.execute(
                    select(SourcePost).where(SourcePost.page_id == page.id)
                )
                posts = posts_result.scalars().all()
                logger.info(f"   - Associated source posts: {len(posts)}")
            else:
                logger.info("ℹ️  No pages found yet")
            
            return True
    
    except Exception as e:
        logger.error(f"❌ Relationship query failed: {e}")
        return False


async def test_database_integrity():
    """Test database integrity and constraints"""
    logger.info("\n🧪 Test 6: Database Integrity")
    
    try:
        async with AsyncSessionLocal() as session:
            # Test unique constraint on email
            user1 = User(
                email="integrity_test@example.com",
                hashed_password="hash1",
                role="viewer"
            )
            session.add(user1)
            await session.commit()
            
            # Try to create duplicate
            user2 = User(
                email="integrity_test@example.com",
                hashed_password="hash2",
                role="viewer"
            )
            session.add(user2)
            
            try:
                await session.commit()
                logger.warning("⚠️  Unique constraint not enforced!")
                return False
            except IntegrityError:
                logger.info("✅ Unique constraint on email working")
                await session.rollback()
                return True
    
    except Exception as e:
        logger.error(f"❌ Integrity test failed: {e}")
        return False


async def main():
    """Run all tests"""
    logger.info("=" * 60)
    logger.info("ROD PLATFORM - Database Integration Tests")
    logger.info("=" * 60)
    
    results = []
    
    # Run tests
    user_id = await test_user_creation()
    results.append(("User Creation", user_id is not None))
    
    page_id = await test_page_creation(user_id)
    results.append(("Page Creation", page_id is not None))
    
    if page_id:
        source_post_id = await test_source_post_creation(page_id)
        results.append(("Source Post Creation", source_post_id is not None))
        
        if source_post_id:
            reup_post_id = await test_reup_post_creation(source_post_id, page_id)
            results.append(("Reup Post Creation", reup_post_id is not None))
    
    relationship_ok = await test_query_relationships()
    results.append(("Query Relationships", relationship_ok))
    
    integrity_ok = await test_database_integrity()
    results.append(("Database Integrity", integrity_ok))
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST RESULTS")
    logger.info("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{test_name:.<40} {status}")
        if result:
            passed += 1
    
    logger.info("=" * 60)
    logger.info(f"Total: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        logger.info("\n✅ All tests passed! Database is ready for development.")
        return 0
    else:
        logger.warning(f"\n⚠️  {len(results) - passed} test(s) failed.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
