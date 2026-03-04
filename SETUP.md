# 🚀 ROD PLATFORM - SETUP GUIDE

> Hướng dẫn triển khai **REUP POST & AI ASSISTANT ZALO** từ 0 -> 1

---

## 📋 Yêu cầu hệ thống

- **Docker & Docker Compose** (để chạy full stack)
- **Node.js 18+** (nếu muốn chạy frontend riêng)
- **Python 3.11+** (nếu muốn chạy backend riêng)
- **Git** (để clone repo)

---

## ⚡ Quick Start (Recommended)

### 1️⃣ Clone & Setup

```bash
cd Rod
cp .env.example .env
```

**Chỉnh sửa `.env` với thông tin API của bạn:**

```env
# Facebook
FACEBOOK_APP_ID=your_app_id
FACEBOOK_APP_SECRET=your_app_secret
FACEBOOK_VERIFY_TOKEN=your_verify_token

# Zalo
ZALO_APP_ID=your_zalo_app_id
ZALO_APP_SECRET=your_zalo_app_secret
ZALO_OA_ACCESS_TOKEN=your_zalo_token

# OpenAI
OPENAI_API_KEY=sk-...

# Security (regenerate these!)
JWT_SECRET=generate-a-random-string-min-32-chars
ENCRYPTION_KEY=generate-a-random-32-byte-hex-key
```

### 2️⃣ Khởi động toàn bộ hệ thống

```bash
docker-compose up -d
```

**Đợi các service khởi động (30-60 giây)**

### 3️⃣ Verify Setup

```bash
# Kiểm tra backend health
curl http://localhost:8000/health

# Kiểm tra PostgreSQL
psql -h localhost -U rod_user -d rod_db -c "SELECT 1"

# Kiểm tra Redis
redis-cli -h localhost ping

# Kiểm tra frontend
curl http://localhost:3000
```

---

## 📁 Cấu trúc Project Đã Tạo

```
Rod/
├── docker-compose.yml          # ✅ Services: postgres, redis, backend, celery, frontend
├── .env.example                # ✅ Environment template
├── .gitignore                  # ✅ Git ignore rules
├── README.md                   # ✅ Main documentation
│
├── backend/
│   ├── Dockerfile              # ✅ Python Alpine container
│   ├── requirements.txt         # ✅ Python dependencies (FastAPI, SQLAlchemy, etc.)
│   ├── .dockerignore           # ✅ Docker build ignore
│   │
│   └── src/
│       ├── __init__.py
│       ├── main.py             # ✅ FastAPI app entry point
│       ├── config.py           # ✅ Settings management (pydantic)
│       ├── celery_app.py       # ✅ Celery + Beat scheduler config
│       │
│       ├── db/
│       │   ├── database.py     # ✅ SQLAlchemy async engine setup
│       │   └── schema.sql      # ✅ Database schema (init + all tables)
│       │
│       ├── models/             # ✅ SQLAlchemy ORM models
│       │   ├── __init__.py
│       │   ├── user.py         # User model for auth
│       │   ├── page.py         # Facebook Page model
│       │   ├── post.py         # SourcePost + ReupPost models
│       │   ├── zalo.py         # ZaloMessage, ZaloConversation, SummaryLog
│       │   └── activity.py     # ActivityLog for audit trail
│       │
│       ├── routes/             # ✅ FastAPI routers
│       │   ├── __init__.py
│       │   ├── auth.py         # Authentication endpoints (placeholder)
│       │   ├── pages.py        # Page management endpoints
│       │   ├── posts.py        # Post management endpoints
│       │   ├── dashboard.py    # Dashboard analytics endpoints
│       │   └── zalo.py         # Zalo API + webhook routes
│       │
│       ├── services/           # ✅ External API wrappers
│       │   ├── __init__.py
│       │   ├── facebook.py     # Facebook Graph API service
│       │   ├── zalo.py         # Zalo OA API service
│       │   └── ai.py           # OpenAI summarization service
│       │
│       ├── workers/            # ✅ Celery tasks
│       │   ├── __init__.py
│       │   ├── reup_worker.py  # Poll Facebook, create pending posts
│       │   ├── post_worker.py  # Publish to Facebook
│       │   └── summary_worker.py # AI summarization
│       │
│       ├── schedulers/         # For future scheduler logic
│       │   └── __init__.py
│       │
│       ├── middlewares/        # FastAPI middleware
│       │   └── __init__.py
│       │
│       ├── utils/              # ✅ Utilities
│       │   ├── __init__.py
│       │   ├── encryption.py   # AES-256 token encryption
│       │   └── logging_config.py # Structured logging
│       │
│       └── tests/              # Unit tests
│
├── frontend/
│   ├── Dockerfile              # ✅ Node 18 Alpine + Next build
│   ├── .dockerignore           # ✅ Docker build ignore
│   ├── package.json            # ✅ Node dependencies + npm scripts
│   ├── next.config.js          # ✅ Next.js configuration
│   ├── tsconfig.json           # ✅ TypeScript config
│   ├── tailwind.config.ts      # ✅ TailwindCSS config
│   ├── postcss.config.js       # ✅ PostCSS config
│   │
│   └── app/
│       ├── page.tsx            # ✅ Home page placeholder
│       ├── layout.tsx          # ✅ Root layout (to be created)
│       ├── (auth)/             # Auth pages (to be created)
│       ├── dashboard/          # Dashboard pages (to be created)
│       ├── pages/              # Page management (to be created)
│       ├── posts/              # Post management (to be created)
│       └── zalo/               # Zalo management (to be created)
│
└── [README.md, SETUP.md, ... etc]
```

---

## 🐳 Docker Services Đang Chạy

| Service | Port | Database | Role |
|---------|------|----------|------|
| **PostgreSQL** | 5432 | `rod_db` | Primary data store |
| **Redis** | 6379 | Mem | Cache + Message broker |
| **Backend (FastAPI)** | 8000 | Connected | API server |
| **Celery Worker** | - | Connected | Background jobs |
| **Celery Beat** | - | Connected | Scheduler (3 lúc 11/16/21h) |
| **Frontend (Next.js)** | 3000 | - | Web UI |

---

## 🔧 Các Câu Lệnh Thường Dùng

### Docker Operations

```bash
# Khởi động tất cả services
docker-compose up -d

# Dừng toàn bộ
docker-compose down

# Xem logs
docker-compose logs -f backend
docker-compose logs -f celery_worker
docker-compose logs -f frontend

# Rebuild (nếu thay đổi Dockerfile)
docker-compose up -d --build

# Xóa volume (database reset)
docker-compose down -v
```

### Backend Development (Local)

```bash
# Install dependencies
pip install -r backend/requirements.txt

# Run FastAPI dev server
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Run Celery worker (separate terminal)
celery -A src.celery_app worker -l info

# Run Celery Beat (separate terminal)
celery -A src.celery_app beat -l info

# Run tests
pytest

# Code quality
black src/
flake8 src/
mypy src/
```

### Frontend Development (Local)

```bash
# Install dependencies
cd frontend
npm install

# Dev server with hot reload
npm run dev
  # Opens http://localhost:3000

# Build for production
npm run build

# Start production server
npm start

# Lint
npm run lint
```

### Database

```bash
# Connect to PostgreSQL
psql -h localhost -U rod_user -d rod_db

# Useful SQL queries
SELECT version();
\dt  -- List tables
\d users  -- Describe table

# Alembic migrations (future)
alembic init migrations
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

### Useful Tools

```bash
# Flower (Celery monitoring)
# Access at: http://localhost:5555
celery -A src.celery_app events --broker=redis://localhost:6379/0

# Redis CLI
redis-cli -h localhost
> KEYS *
> GET key_name
> FLUSHALL

# Inspect running containers
docker ps
docker exec -it rod_backend sh
docker exec -it rod_postgres psql -U rod_user -d rod_db
```

---

## ✅ Checklist Triển Khai

### Step 1: ✅ Setup repo & Docker
- [x] Directory structure created
- [x] Docker Compose configured (postgres + redis + backend + celery + frontend)
- [x] Database schema defined
- [x] Environment template created
- [x] README & SETUP guide

### Step 2: ⏳ PostgreSQL & Migrations
- [ ] Create Alembic migration system
- [ ] Initialize database with schema
- [ ] Test database connectivity

### Step 3: ⏳ Auth System
- [ ] Implement JWT token generation
- [ ] RBAC middleware (admin, editor, viewer)
- [ ] User login/logout endpoints
- [ ] Password hashing with bcrypt

### Step 4: ⏳ Facebook Graph API
- [ ] Implement FacebookService
- [ ] Page CRUD endpoints
- [ ] Metadata fetching from Graph API
- [ ] Page status toggle

### Step 5: ⏳ Reup Worker
- [ ] Implement poll_facebook_posts task
- [ ] Create pending_posts logic
- [ ] Integrate with database

### Step 6: ⏳ Post Publishing
- [ ] Implement post_worker (publish to Facebook)
- [ ] Approval workflow
- [ ] Retry logic with exponential backoff
- [ ] Sync engagement stats

### Step 7: ⏳ Dashboard API
- [ ] Metric cards endpoint
- [ ] Chart data endpoints (line/bar charts)
- [ ] Top posts endpoint

### Step 8: ⏳ Frontend Dashboard
- [ ] Pages management page
- [ ] Posts management page
- [ ] Dashboard with charts
- [ ] UI components with shadcn

### Step 9: ⏳ Zalo Webhook Integration
- [ ] Webhook endpoint implementation
- [ ] Message storage
- [ ] Webhook signature verification

### Step 10: ⏳ AI Summarization
- [ ] OpenAI integration
- [ ] Scheduler (11:00, 16:00, 21:00)
- [ ] Prevent empty summary spam
- [ ] Zalo message sending

### Step 11: ⏳ File Processing
- [ ] PDF text extraction
- [ ] DOCX text extraction
- [ ] Document summarization

### Step 12: ⏳ Ops & Monitoring
- [ ] Structured logging (structlog)
- [ ] Error handling & retries
- [ ] Alert system (email/Slack)
- [ ] Rate limiting

### Step 13: ⏳ Testing
- [ ] Unit tests for services
- [ ] Integration tests
- [ ] Coverage reports

### Step 14: ⏳ Deployment
- [ ] Production Dockerfile optimizations
- [ ] Kubernetes manifests (optional)
- [ ] CI/CD pipeline
- [ ] Deployment guide

---

## 🚨 Troubleshooting

### `PostgreSQL connection refused`
```bash
# Check if postgres is running
docker ps | grep postgres

# Check logs
docker logs rod_postgres

# Reset database
docker-compose down -v
docker-compose up -d postgres
```

### `Redis connection failed`
```bash
docker logs rod_redis
docker exec -it rod_redis redis-cli ping
```

### `Backend fails to start`
```bash
docker logs rod_backend

# Check requirements
pip install -r backend/requirements.txt

# Check Python version
python --version  # Should be 3.11+
```

### `Frontend can't connect to backend`
```bash
# Check backend is running
curl http://localhost:8000/health

# Check CORS settings in backend/src/main.py
# Check API URL in frontend .env
```

### `Celery tasks not running`
```bash
docker logs rod_celery_worker
docker logs rod_celery_beat

# Check Redis connection
docker exec -it rod_redis redis-cli ping
```

---

## 📚 Useful Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy Async](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Celery Documentation](https://docs.celeryproject.org/)
- [Next.js 14 App Router](https://nextjs.org/docs)
- [TailwindCSS + shadcn/ui](https://ui.shadcn.com/)
- [Facebook Graph API](https://developers.facebook.com/docs/graph-api)
- [Zalo API Documentation](https://developers.zalo.me/)

---

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/your-feature`
2. Commit changes: `git commit -am 'Add feature'`
3. Push to branch: `git push origin feature/your-feature`
4. Create Pull Request

---

**Happy coding! 🎉**
