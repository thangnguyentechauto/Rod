# Rod Platform 🚀

**Reup Post & AI Assistant Zalo** — Hệ thống tự động hóa nội dung & chatbot AI

## 📦 Tech Stack

### Backend
- **FastAPI** + Python 3.11
- **PostgreSQL** — Primary data store  
- **Redis** — Cache & message broker
- **Celery** — Async job queue & scheduler
- **OpenAI API** — AI summarization

### Frontend
- **Next.js 14** (App Router)
- **TailwindCSS** + **shadcn/ui**
- **Recharts** — Data visualization
- **Axios** — HTTP client

### DevOps
- **Docker Compose** — Local development
- **PostgreSQL** + **Redis** services

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose installed
- Node.js 18+ (for frontend development)
- Python 3.11+ (for backend development)

### 1. Clone & Setup Environment

```bash
cd Rod
cp .env.example .env
```

Edit `.env` with your API keys:
```env
FACEBOOK_APP_ID=your-id
FACEBOOK_APP_SECRET=your-secret
ZALO_APP_ID=your-id
ZALO_APP_SECRET=your-secret
OPENAI_API_KEY=your-key
JWT_SECRET=your-secret-min-32-chars
ENCRYPTION_KEY=your-32-byte-hex-key
```

### 2. Start Services

```bash
docker-compose up -d
```

Services will start on:
- **Backend API**: http://localhost:8000
- **Frontend**: http://localhost:3000
- **PostgreSQL**: localhost:5432 (rod_user/rod_password)
- **Redis**: localhost:6379

### 3. Verify Setup

```bash
# Check backend health
curl http://localhost:8000/health

# Check frontend
curl http://localhost:3000
```

### 4. Database Initialization

The database schema is automatically created on first startup from `backend/src/db/schema.sql`.

---

## 📁 Project Structure

```
Rod/
├── backend/                          # FastAPI application
│   ├── src/
│   │   ├── main.py                   # FastAPI app entry
│   │   ├── config.py                 # Settings management
│   │   ├── celery_app.py             # Celery configuration
│   │   ├── routes/                   # API endpoints
│   │   │   ├── auth.py               # Authentication
│   │   │   ├── pages.py              # Page management
│   │   │   ├── posts.py              # Post management
│   │   │   ├── dashboard.py          # Dashboard metrics
│   │   │   └── zalo.py               # Zalo integration & webhooks
│   │   ├── models/                   # SQLAlchemy ORM models
│   │   ├── services/                 # Business logic
│   │   │   ├── facebook.py           # Facebook Graph API wrapper
│   │   │   ├── zalo.py               # Zalo OA API wrapper
│   │   │   └── ai.py                 # OpenAI wrapper
│   │   ├── workers/                  # Celery tasks
│   │   │   ├── reup_worker.py        # Polling & creating pending posts
│   │   │   ├── post_worker.py        # Publishing to Facebook
│   │   │   └── summary_worker.py     # Zalo message summarization
│   │   ├── db/                       # Database
│   │   │   ├── database.py           # SQLAlchemy setup
│   │   │   ├── schema.sql            # Database schema
│   │   │   └── migrations/           # Alembic migrations (future)
│   │   ├── middlewares/              # FastAPI middleware
│   │   └── tests/                    # Unit tests
│   ├── requirements.txt              # Python dependencies
│   └── Dockerfile                    # Backend container image
│
├── frontend/                         # Next.js application
│   ├── app/                          # App router directory
│   │   ├── layout.tsx                # Root layout
│   │   ├── page.tsx                  # Home page
│   │   ├── (auth)/                   # Auth routes
│   │   ├── dashboard/                # Dashboard pages
│   │   ├── pages/                    # Page management pages
│   │   ├── posts/                    # Post management pages
│   │   └── zalo/                     # Zalo management pages
│   ├── components/                   # React components
│   │   ├── ui/                       # shadcn/ui components
│   │   ├── charts/                   # Chart components
│   │   └── shared/                   # Shared components
│   ├── lib/                          # Utilities
│   │   ├── api.ts                    # API client
│   │   └── hooks/                    # Custom React hooks
│   ├── public/                       # Static assets
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.js
│   ├── tailwind.config.ts
│   └── Dockerfile
│
├── docker-compose.yml                # Docker Compose configuration
├── .env.example                      # Environment variables template
├── .gitignore
└── README.md                         # This file
```

---

## 🛠️ Development Commands

### Backend

```bash
# Install dependencies
pip install -r backend/requirements.txt

# Run development server
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Run Celery worker
celery -A src.celery_app worker -l info

# Run Celery Beat scheduler
celery -A src.celery_app beat -l info

# Run tests
pytest
```

### Frontend

```bash
# Install dependencies
cd frontend
npm install

# Development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint code
npm run lint
```

---

## 📋 Implementation Roadmap

Follow these steps in order:

- [ ] **Step 1**: ✅ Setup repo, Docker Compose (COMPLETED)
- [ ] **Step 2**: PostgreSQL schema & migrations
- [ ] **Step 3**: Auth system (JWT, RBAC middleware)
- [ ] **Step 4**: Facebook Graph API service + Page CRUD API
- [ ] **Step 5**: Reup Worker (polling, pending post creation)
- [ ] **Step 6**: Post approval flow + Post Worker
- [ ] **Step 7**: Dashboard API + Frontend Dashboard
- [ ] **Step 8**: Frontend Pages & Posts management
- [ ] **Step 9**: Zalo Webhook + Message storage
- [ ] **Step 10**: AI Summary service + Scheduler
- [ ] **Step 11**: File processing (PDF/DOCX)
- [ ] **Step 12**: Retry logic, logging, alerting
- [ ] **Step 13**: Unit tests
- [ ] **Step 14**: Deploy guide & documentation

---

## 🔐 Security

- ✅ Access tokens encrypted with AES-256 before storage
- ✅ JWT for API authentication
- ✅ RBAC (admin, editor, viewer roles)
- ✅ Rate limiting on endpoints
- ✅ Zalo webhook signature verification
- ✅ CORS configuration
- ✅ Environment variables for secrets

---

## 📊 Database Schema

Main tables:
- **users** — Authentication & RBAC
- **pages** — Facebook pages configuration
- **source_posts** — Original posts from Facebook
- **reup_posts** — Posts scheduled for reposting
- **post_stats** — Engagement metrics
- **zalo_messages** — Received Zalo messages
- **zalo_conversations** — Conversation configuration
- **summary_logs** — Summarization history
- **activity_logs** — User action audit trail

See [backend/src/db/schema.sql](backend/src/db/schema.sql) for full schema.

---

## 🔗 API Documentation

Once backend is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 📧 Support & Issues

For issues or questions, please create an issue in the repository.

---

**Made with ❤️ for automation & AI**
