-- 智能情绪日记助手 - 数据库Schema
-- SQLite数据库设计

PRAGMA foreign_keys = ON;

-- 日记条目表
CREATE TABLE IF NOT EXISTS diary_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    photo_path TEXT,
    date TEXT NOT NULL,
    emotion TEXT DEFAULT '平静',
    polarity INTEGER DEFAULT 0,
    sentiment_score REAL DEFAULT 0.5,
    keywords TEXT,
    summary TEXT,
    cause_analysis TEXT,
    suggestion TEXT,
    emotion_color TEXT DEFAULT '#808080',
    emotion_emoji TEXT DEFAULT '📝',
    word_count INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- 运动记录表
CREATE TABLE IF NOT EXISTS exercises (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_id INTEGER,
    exercise_type TEXT NOT NULL,
    duration_minutes INTEGER DEFAULT 0,
    calories REAL DEFAULT 0,
    date TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (entry_id) REFERENCES diary_entries(id) ON DELETE SET NULL
);

-- 标签表（用于自定义分类）
CREATE TABLE IF NOT EXISTS tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    color TEXT DEFAULT '#808080',
    icon TEXT DEFAULT '📌',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- 索引优化
CREATE INDEX IF NOT EXISTS idx_entries_date ON diary_entries(date);
CREATE INDEX IF NOT EXISTS idx_entries_emotion ON diary_entries(emotion);
CREATE INDEX IF NOT EXISTS idx_entries_updated ON diary_entries(updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_exercises_date ON exercises(date);
CREATE INDEX IF NOT EXISTS idx_exercises_entry ON exercises(entry_id);

-- 视图：周统计
CREATE VIEW IF NOT EXISTS weekly_stats AS
SELECT 
    date,
    emotion,
    COUNT(*) as count,
    AVG(sentiment_score) as avg_sentiment
FROM diary_entries
WHERE date >= date('now', '-7 days')
GROUP BY date, emotion;

-- 视图：月统计
CREATE VIEW IF NOT EXISTS monthly_stats AS
SELECT 
    strftime('%Y-%m', date) as month,
    emotion,
    COUNT(*) as count,
    AVG(sentiment_score) as avg_sentiment
FROM diary_entries
WHERE date >= date('now', '-30 days')
GROUP BY month, emotion;
