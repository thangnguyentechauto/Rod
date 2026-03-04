#!/usr/bin/env python
"""
Database migration management script
Uses Alembic to handle database schema migrations
"""

import asyncio
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alembic.config import Config
from alembic import command
from src.config import settings
from src.db.database import engine, Base, AsyncSessionLocal
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def create_uuid_extension():
    """Create UUID extension if not exists"""
    async with engine.begin() as conn:
        await conn.execute(text('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"'))
        logger.info("UUID extension created/verified")


def get_alembic_config():
    """Get Alembic configuration object"""
    # Get the directory where this script is located
    basedir = Path(__file__).parent
    config_path = str(basedir / "alembic.ini")
    
    config = Config(config_path)
    # Ensure the sqlalchemy.url is set from environment
    config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
    
    return config


async def init_database():
    """Initialize database with migrations"""
    logger.info("Initializing database...")
    
    try:
        # Create UUID extension first
        await create_uuid_extension()
        
        # Get Alembic config
        config = get_alembic_config()
        
        # Run migrations
        logger.info("Running database migrations...")
        command.upgrade(config, "head")
        logger.info("✅ Database initialized successfully!")
        
    except Exception as e:
        logger.error(f"❌ Error initializing database: {e}")
        raise


async def downgrade_database():
    """Downgrade database (useful for testing)"""
    logger.warning("Downgrading database to initial state...")
    
    try:
        config = get_alembic_config()
        command.downgrade(config, "base")
        logger.info("✅ Database downgraded successfully!")
        
    except Exception as e:
        logger.error(f"❌ Error downgrading database: {e}")
        raise


async def show_migration_status():
    """Show current migration status"""
    try:
        config = get_alembic_config()
        logger.info("Current migration heads:")
        command.heads(config)
        
    except Exception as e:
        logger.error(f"Error checking migration status: {e}")


async def migrate_to_revision(revision: str):
    """Migrate to a specific revision"""
    try:
        config = get_alembic_config()
        logger.info(f"Migrating to revision: {revision}")
        command.upgrade(config, revision)
        logger.info(f"✅ Successfully migrated to {revision}")
        
    except Exception as e:
        logger.error(f"Error migrating to {revision}: {e}")
        raise


async def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python manage_db.py [command]")
        print("\nAvailable commands:")
        print("  init              - Initialize database with migrations")
        print("  downgrade         - Downgrade database")
        print("  status            - Show migration status")
        print("  migrate <rev>     - Migrate to specific revision")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "init":
        await init_database()
    elif command == "downgrade":
        await downgrade_database()
    elif command == "status":
        await show_migration_status()
    elif command == "migrate":
        if len(sys.argv) < 3:
            logger.error("Please provide revision: migrate <revision>")
            sys.exit(1)
        revision = sys.argv[2]
        await migrate_to_revision(revision)
    else:
        logger.error(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
