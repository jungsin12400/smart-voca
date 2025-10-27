# 2025-10-27 - Smart Vocab - 로깅 설정
# 파일 위치: utils/logger.py
# 목적: 애플리케이션 로깅 설정 및 관리

import logging
import sys
from pathlib import Path
import config


def setup_logger(name: str = None) -> logging.Logger:
    """
    로거 설정 및 반환
    
    Args:
        name: 로거 이름 (None이면 루트 로거)
    
    Returns:
        설정된 Logger 객체
    """
    logger = logging.getLogger(name)
    
    # 이미 핸들러가 설정되어 있으면 재설정 방지
    if logger.handlers:
        return logger
    
    logger.setLevel(getattr(logging, config.LOG_LEVEL))
    
    # 포맷터 생성
    formatter = logging.Formatter(
        fmt=config.LOG_FORMAT,
        datefmt=config.LOG_DATE_FORMAT
    )
    
    # 파일 핸들러 (logs/app.log)
    file_handler = logging.FileHandler(
        config.LOG_FILE,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # 콘솔 핸들러
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # 핸들러 추가
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    특정 모듈용 로거 반환
    
    Args:
        name: 모듈명 (__name__ 사용 권장)
    
    Returns:
        Logger 객체
    """
    return logging.getLogger(name)


# 애플리케이션 시작 시 루트 로거 초기화
def initialize_logging():
    """애플리케이션 로깅 초기화"""
    root_logger = setup_logger()
    root_logger.info("=" * 60)
    root_logger.info(f"{config.APP_NAME} v{config.APP_VERSION} 시작")
    root_logger.info("=" * 60)