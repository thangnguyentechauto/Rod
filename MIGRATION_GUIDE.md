# Step 2: Database Schema & Migrations Guide

> Setup Alembic migrations and initialize PostgreSQL database

---

## 🎯 What We've Created

### Alembic Migration System
```
backend/
├── alembic/
│   ├── versions/
│   │   └── 001_initial_schema.py      # Initial schema with all 9 tables
│   ├── env.py                          # Alembic environment config
│   ├── script.py.mako                 # Migration template
│   └── __init__.py
├── alembic.ini                         # Alembic configuration
├── manage_db.py                        # Database management CLI
├── test_db.py                          # Database verification script
└── docker-entrypoint.sh                # Docker init script
```

### Database Tables Created
1. **users** — Authentication & RBAC
2. **pages** — Facebook pages
3. **source_posts** — Original posts from Facebook
4. **reup_posts** — Posts to be reposted
5. **post_stats** — Engagement metrics
6. **zalo_messages** — Zalo message storage
7. **summary_logs** — Summarization history
8. **zalo_conversations** — Conversation config
9. **activity_logs** — Audit trail

---

## 🚀 Running Database Setup

### Option A: Using Docker (Recommended)

```bash
# 1. Start from Rod directory
cd Rod

# 2. Start services
docker-compose up -d

# 3. Check backend logs
docker-compose logs -f backend

# The database will initialize automatically on backend startup
```

**What happens:**
- PostgreSQL starts
- Redis starts
- Backend starts → initializes database → runs migrations
- Celery services start

### Option B: Local Development

```bash
# 1. Create Python virtual environment
cd backend
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start PostgreSQL locally (must be running)
# On Windows: Use WSL2 or Docker Desktop's built-in PostgreSQL

# 4. Run migrations
python manage_db.py init

# 5. Test database
python test_db.py

# 6. Start FastAPI
uvicorn src.main:app --reload
```

---

## 📋 Management Commands

### Initialize Database
```bash
python manage_db.py init
```
Runs all pending migrations up to the latest version.

### Check Migration Status
```bash
python manage_db.py status
```
Shows current migration heads and history.

### Downgrade Database (Testing)
```bash
python manage_db.py downgrade
```
⚠️ **Warning**: Deletes all data! Only use for testing.

### Migrate to Specific Version
```bash
python manage_db.py migrate <revision>
```
Example: `python manage_db.py migrate 001_initial`

---

## ✅ Verify Database Setup

### Using Test Script
```bash
# From backend directory
python test_db.py
```

Output should show:
```
✅ Database connection successful
✅ All 9 tables exist
✅ uuid-ossp extension present
✅ Database is properly initialized and ready!
```

### Manual SQL Verification
```bash
# Connect to PostgreSQL
psql -h localhost -U rod_user -d rod_db

# List tables
\dt

# Describe a table
\d users

# Count rows
SELECT COUNT(*) FROM users;

# Exit
\q
```

### Docker Verification
```bash
# Connect to PostgreSQL inside Docker
docker exec -it rod_postgres psql -U rod_user -d rod_db

# Or check from outside
docker exec rod_postgres psql -U rod_user -d rod_db -c "\dt"
```

---

## 🔧 Creating New Migrations

If you modify models and need a new migration:

### 1. Modify a model
```python
# In src/models/page.py
class Page(Base):
    # ... existing fields ...
    new_field = Column(String(100), nullable=True)  # Add new field
```

### 2. Create migration file
```bash
cd backend

# Option A: Auto-generate from model changes
alembic revision --autogenerate -m "add new_field to pages"

# Option B: Create empty migration
alembic revision -m "add new_field to pages"
```

### 3. Edit migration file
```python
# In alembic/versions/002_add_new_field.py

def upgrade() -> None:
    op.add_column('pages', 
        sa.Column('new_field', sa.String(100), nullable=True)
    )

def downgrade() -> None:
    op.drop_column('pages', 'new_field')
```

### 4. Run migration
```bash
python manage_db.py init
# Or
alembic upgrade head
```

---

## 📊 Database Diagram

```
Users (auth)
├─ id (UUID, PK)
├─ email (unique)
├─ hashed_password
├─ role (admin,editor,viewer)
└─ timestamps

Pages (FB pages)
├─ id (UUID, PK)
├─ facebook_page_id (unique)
├─ name
├─ access_token (encrypted)
├─ reup_config (JSON)
└─ status (active,inactive)
    │
    └─ one-to-many with SourcePosts
       └─ one-to-many with ReupPosts
          ├─ status (pending,approved,posted,rejected,failed)
          └─ one-to-many with PostStats

ZaloMessages
├─ conversation_id
├─ message_type (text,file,image)
├─ content
├─ summarized (bool)
└─ summary_batch_id (refs SummaryLogs)

ZaloConversations
├─ conversation_id (unique)
├─ summary_enabled
└─ schedule_times (JSON: ["11:00","16:00","21:00"])

ActivityLogs (audit)
├─ user_id
├─ action
├─ resource_type
└─ metadata (JSON)
```

---

## 🐛 Troubleshooting

### "Connection refused" error
```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Check logs
docker logs rod_postgres

# Restart PostgreSQL
docker-compose restart postgres
```

### "UUID extension not found" error
```bash
# The migration should create it automatically, but if not:
psql -h localhost -U rod_user -d rod_db -c "CREATE EXTENSION uuid-ossp"
```

### "Table already exists" error
- Database was already initialized
- Either run the app (it will skip) or downgrade + reinit

### Migration conflicts
```bash
# Reset everything
docker-compose down -v
docker-compose up -d

# Or manually
python manage_db.py downgrade
python manage_db.py init
```

---

## 🔐 Security Notes

1. **Access tokens are encrypted** before storage (implemented in Step 3)
2. **Database password** stored in `.env` (never commit)
3. **All user actions logged** in activity_logs table
4. **Foreign keys enforced** at database level
5. **Indexes on key columns** for performance

---

## 📈 Next Steps (Step 3)

After database is initialized:
- Implement JWT authentication
- Create RBAC middleware (admin, editor, viewer)
- User login/logout endpoints
- Password hashing with bcrypt

---

## 📚 Useful Resources

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy 2.0 Async](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [PostgreSQL psql Commands](https://www.postgresql.org/docs/current/app-psql.html)
- [Database Design Best Practices](https://en.wikipedia.org/wiki/Database_design)

---

**Database initialization complete! Ready for Step 3. 🎉**
