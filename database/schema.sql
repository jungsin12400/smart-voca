-- 2025-10-27 - Smart Vocab - 데이터베이스 스키마
-- 파일 위치: database/schema.sql
-- 목적: 전체 테이블 생성 SQL

-- 1. 단어장 카테고리 테이블
CREATE TABLE IF NOT EXISTS word_categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_categories_name ON word_categories(category_name);

-- 2. 단어 테이블
CREATE TABLE IF NOT EXISTS words (
    word_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    english_word TEXT NOT NULL,
    korean_meaning TEXT NOT NULL,
    part_of_speech TEXT,
    example_sentence TEXT,
    pronunciation TEXT,
    difficulty_level TEXT CHECK(difficulty_level IN ('쉬움', '보통', '어려움')),
    memo TEXT,
    is_favorite BOOLEAN NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES word_categories(category_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_words_english ON words(english_word);
CREATE INDEX IF NOT EXISTS idx_words_category ON words(category_id);
CREATE INDEX IF NOT EXISTS idx_words_favorite ON words(is_favorite);

-- 3. 학습 기록 테이블
CREATE TABLE IF NOT EXISTS learning_records (
    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id INTEGER NOT NULL,
    learning_type TEXT NOT NULL CHECK(learning_type IN ('암기', '시험', '복습')),
    learning_mode TEXT NOT NULL CHECK(learning_mode IN ('영→한', '한→영')),
    is_correct BOOLEAN NOT NULL,
    learned_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (word_id) REFERENCES words(word_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_learning_word ON learning_records(word_id);
CREATE INDEX IF NOT EXISTS idx_learning_date ON learning_records(learned_at);
CREATE INDEX IF NOT EXISTS idx_learning_correct ON learning_records(is_correct);

-- 4. 시험 세션 테이블
CREATE TABLE IF NOT EXISTS test_sessions (
    test_id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_type TEXT NOT NULL CHECK(test_type IN ('단답형', '객관식', '서술형')),
    total_questions INTEGER NOT NULL,
    correct_answers INTEGER NOT NULL,
    started_at DATETIME NOT NULL,
    finished_at DATETIME NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_test_date ON test_sessions(started_at);

-- 5. 시험 상세 테이블
CREATE TABLE IF NOT EXISTS test_details (
    detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id INTEGER NOT NULL,
    word_id INTEGER NOT NULL,
    user_answer TEXT,
    is_correct BOOLEAN NOT NULL,
    FOREIGN KEY (test_id) REFERENCES test_sessions(test_id) ON DELETE CASCADE,
    FOREIGN KEY (word_id) REFERENCES words(word_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_test_details_test ON test_details(test_id);
CREATE INDEX IF NOT EXISTS idx_test_details_word ON test_details(word_id);

-- 6. 일일 학습 목표 테이블
CREATE TABLE IF NOT EXISTS daily_goals (
    goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
    goal_date DATE NOT NULL UNIQUE,
    target_word_count INTEGER NOT NULL,
    achieved_word_count INTEGER NOT NULL DEFAULT 0,
    is_achieved BOOLEAN NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_daily_goals_date ON daily_goals(goal_date);

-- 7. 사용자 설정 테이블
CREATE TABLE IF NOT EXISTS user_settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT NOT NULL,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 기본 카테고리 삽입
INSERT OR IGNORE INTO word_categories (category_name, description) 
VALUES ('미분류', '기본 카테고리');

-- 기본 설정 삽입
INSERT OR IGNORE INTO user_settings (setting_key, setting_value) 
VALUES 
    ('theme', 'light'),
    ('daily_goal', '30'),
    ('auto_save', 'true'),
    ('font_size', 'medium');