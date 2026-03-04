#!/usr/bin/env python
"""
Database connection test script
Verifies that the database is properly initialized and accessible
"""

import asyncio
import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from src.config import settings
from src.db.database import engine, AsyncSessionLocal, Base
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_database_connection():
    """Test basic database connectivity"""
    logger.info("Testing database connection...")
    
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1"))
            value = result.scalar()
            if value == 1:
                logger.info("✅ Database connection successful")
                return True
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        return False


async def check_tables_exist():
    """Check if all required tables exist in database"""
    logger.info("\nChecking database tables...")
    
    required_tables = [
        'users',
        'pages',
        'source_posts',
        'reup_posts',
        'post_stats',
        'zalo_messages',
        'summary_logs',
        'zalo_conversations',
        'activity_logs'
    ]
    
    try:
        async with engine.begin() as conn:
            # Get list of tables
            result = await conn.execute(text("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            existing_tables = [row[0] for row in result.fetchall()]
            
            all_exist = True
            for table in required_tables:
                if table in existing_tables:
                    logger.info(f"  ✅ {table}")
                else:
                    logger.warning(f"  ❌ {table} (missing)")
                    all_exist = False
            
            if all_exist:
                logger.info(f"\n✅ All {len(required_tables)} tables exist")
            else:
                logger.warning(f"\n⚠️  Some tables are missing")
            
            return all_exist
    
    except Exception as e:
        logger.error(f"Error checking tables: {e}")
        return False


async def check_indexes():
    """Check if all indexes are created"""
    logger.info("\nChecking database indexes...")
    
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text("""
                SELECT indexname FROM pg_indexes 
                WHERE schemaname = 'public'
            """))
            indexes = [row[0] for row in result.fetchall()]
            
            logger.info(f"Found {len(indexes)} indexes")
            for idx in sorted(indexes)[:10]:  # Show first 10
                logger.info(f"  - {idx}")
            
            if len(indexes) > 10:
                logger.info(f"  ... and {len(indexes) - 10} more")
            
            return len(indexes) > 0
    
    except Exception as e:
        logger.error(f"Error checking indexes: {e}")
        return False


async def check_extensions():
    """Check if necessary extensions are installed"""
    logger.info("\nChecking database extensions...")
    
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text("""
                SELECT extname FROM pg_extension
            """))
            extensions = [row[0] for row in result.fetchall()]
            
            logger.info(f"Installed extensions: {', '.join(extensions)}")
            
            if 'uuid-ossp' in extensions:
                logger.info("✅ uuid-ossp extension present")
            else:
                logger.warning("❌ uuid-ossp extension not found")
            
            return 'uuid-ossp' in extensions
    
    except Exception as e:
        logger.error(f"Error checking extensions: {e}")
        return False


async def get_table_row_counts():
    """Get row counts for each table"""
    logger.info("\nTable row counts:")
    
    tables = [
        'users',
        'pages',
        'source_posts',
        'reup_posts',
        'post_stats',
        'zalo_messages',
        'summary_logs',
        'zalo_conversations',
        'activity_logs'
    ]
    
    try:
        async with engine.begin() as conn:
            for table in tables:
                try:
                    result = await conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = result.scalar()
                    logger.info(f"  {table}: {count} rows")
                except Exception as e:
                    logger.warning(f"  {table}: Error - {e}")
    
    except Exception as e:
        logger.error(f"Error getting row counts: {e}")


async def main():
    """Run all tests"""
    logger.info("=" * 60)
    logger.info("ROD PLATFORM - Database Verification")
    logger.info("=" * 60)
    logger.info(f"Database URL: {settings.DATABASE_URL.split('@')[1]}")
    logger.info("=" * 60)
    
    # Run tests
    connection_ok = await test_database_connection()
    
    if not connection_ok:
        logger.error("\n❌ Cannot proceed - database connection failed")
        return 1
    
    tables_ok = await check_tables_exist()
    extensions_ok = await check_extensions()
    indexes_ok = await check_indexes()
    
    await get_table_row_counts()
    
    logger.info("\n" + "=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    logger.info(f"Connection: {'✅ PASS' if connection_ok else '❌ FAIL'}")
    logger.info(f"Tables:     {'✅ PASS' if tables_ok else '⚠️  INCOMPLETE'}")
    logger.info(f"Extensions: {'✅ PASS' if extensions_ok else '❌ FAIL'}")
    logger.info(f"Indexes:    {'✅ PASS' if indexes_ok else '❌ FAIL'}")
    logger.info("=" * 60)
    
    if connection_ok and tables_ok:
        logger.info("\n✅ Database is properly initialized and ready!")
        return 0
    else:
        logger.warning("\n⚠️  Database has issues. Please run migrations.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
