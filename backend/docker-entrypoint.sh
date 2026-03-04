#!/bin/bash
# Database initialization script for Docker
# This script runs migrations when the container starts

set -e

echo "🗄️  Waiting for PostgreSQL to be ready..."
while ! nc -z postgres 5432; do
  sleep 1
done
echo "✅ PostgreSQL is ready!"

echo "📊 Running database migrations..."
cd /app

# Check if we should use Alembic or fallback to init_db
if [ -d "alembic" ] && [ -f "alembic.ini" ]; then
  echo "Using Alembic for migrations..."
  python manage_db.py init
else
  echo "Alembic not found, using init_db fallback..."
  python -c "import asyncio; from src.db.database import init_db; asyncio.run(init_db())"
fi

echo "✅ Database initialization complete!"
