-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Quản lý trang Facebook
CREATE TABLE IF NOT EXISTS pages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  facebook_page_id VARCHAR(100) UNIQUE NOT NULL,
  name VARCHAR(255) NOT NULL,
  access_token TEXT NOT NULL,
  thumbnail_url TEXT,
  status VARCHAR(20) DEFAULT 'active',
  reup_config JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Bài viết gốc từ Facebook
CREATE TABLE IF NOT EXISTS source_posts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  page_id UUID REFERENCES pages(id),
  facebook_post_id VARCHAR(100) UNIQUE NOT NULL,
  content TEXT,
  media_urls TEXT[],
  original_likes INT DEFAULT 0,
  original_comments INT DEFAULT 0,
  original_shares INT DEFAULT 0,
  posted_at TIMESTAMPTZ NOT NULL,
  fetched_at TIMESTAMPTZ DEFAULT NOW()
);

-- Bài đăng reup
CREATE TABLE IF NOT EXISTS reup_posts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_post_id UUID REFERENCES source_posts(id),
  page_id UUID REFERENCES pages(id),
  status VARCHAR(20) DEFAULT 'pending',
  hashtags TEXT[],
  append_source BOOLEAN DEFAULT TRUE,
  facebook_post_id VARCHAR(100),
  scheduled_at TIMESTAMPTZ,
  posted_at TIMESTAMPTZ,
  rejected_reason TEXT,
  retry_count INT DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Thống kê tương tác
CREATE TABLE IF NOT EXISTS post_stats (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  reup_post_id UUID REFERENCES reup_posts(id),
  likes INT DEFAULT 0,
  comments INT DEFAULT 0,
  shares INT DEFAULT 0,
  reach INT DEFAULT 0,
  recorded_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tin nhắn Zalo
CREATE TABLE IF NOT EXISTS zalo_messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  conversation_id VARCHAR(100) NOT NULL,
  sender_id VARCHAR(100),
  sender_name VARCHAR(255),
  message_type VARCHAR(20) DEFAULT 'text',
  content TEXT,
  file_url TEXT,
  file_type VARCHAR(10),
  summarized BOOLEAN DEFAULT FALSE,
  summary_batch_id UUID,
  received_at TIMESTAMPTZ DEFAULT NOW()
);

-- Lịch sử tóm tắt
CREATE TABLE IF NOT EXISTS summary_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  conversation_id VARCHAR(100) NOT NULL,
  batch_id UUID UNIQUE DEFAULT gen_random_uuid(),
  message_count INT,
  summary_content TEXT,
  tokens_used INT,
  sent_at TIMESTAMPTZ DEFAULT NOW(),
  trigger_type VARCHAR(20)
);

-- Cấu hình Zalo conversations
CREATE TABLE IF NOT EXISTS zalo_conversations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  conversation_id VARCHAR(100) UNIQUE NOT NULL,
  name VARCHAR(255),
  summary_enabled BOOLEAN DEFAULT TRUE,
  schedule_times JSONB DEFAULT '["11:00", "16:00", "21:00"]',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Users & Auth
CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email VARCHAR(255) UNIQUE NOT NULL,
  hashed_password TEXT NOT NULL,
  full_name VARCHAR(255),
  role VARCHAR(20) DEFAULT 'viewer',
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Activity Logs
CREATE TABLE IF NOT EXISTS activity_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),
  action VARCHAR(255) NOT NULL,
  resource_type VARCHAR(50),
  resource_id VARCHAR(100),
  metadata JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create Indexes
CREATE INDEX IF NOT EXISTS idx_pages_status ON pages(status);
CREATE INDEX IF NOT EXISTS idx_reup_posts_status ON reup_posts(status);
CREATE INDEX IF NOT EXISTS idx_reup_posts_page_id ON reup_posts(page_id);
CREATE INDEX IF NOT EXISTS idx_reup_posts_created_at ON reup_posts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_source_posts_page_id ON source_posts(page_id, posted_at DESC);
CREATE INDEX IF NOT EXISTS idx_zalo_messages_summarized ON zalo_messages(conversation_id, summarized);
CREATE INDEX IF NOT EXISTS idx_zalo_messages_received_at ON zalo_messages(received_at DESC);
CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id ON activity_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_activity_logs_created_at ON activity_logs(created_at DESC);
