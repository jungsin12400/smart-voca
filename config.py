# 2025-10-27 - Smart Vocab - 전역 설정
# 파일 위치: config.py
# 목적: 데이터베이스 경로, 로그 설정 등 전역 설정 관리

import os
from pathlib import Path

# 프로젝트 루트 디렉토리
BASE_DIR = Path(__file__).resolve().parent

# 데이터베이스 설정
DATABASE_DIR = BASE_DIR / 'database'
DATABASE_PATH = DATABASE_DIR / 'vocab.db'
SCHEMA_PATH = DATABASE_DIR / 'schema.sql'

# 로그 설정
LOG_DIR = BASE_DIR / 'logs'
LOG_FILE = LOG_DIR / 'app.log'
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

# 리소스 설정
RESOURCE_DIR = BASE_DIR / 'resources'
ICON_DIR = RESOURCE_DIR / 'icons'
STYLE_DIR = RESOURCE_DIR / 'styles'

# 애플리케이션 설정
APP_NAME = 'Smart Vocab'
APP_VERSION = '1.0.0'

# 기본 설정값
DEFAULT_SETTINGS = {
    'theme': 'light',
    'daily_goal': 30,
    'auto_save': True,
    'font_size': 'medium'
}

# 카테고리 설정
DEFAULT_CATEGORY = '미분류'

# 디렉토리가 없으면 생성
LOG_DIR.mkdir(exist_ok=True)
DATABASE_DIR.mkdir(exist_ok=True)