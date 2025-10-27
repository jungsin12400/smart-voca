# 2025-10-27 - Smart Vocab - 데이터베이스 관리자
# 파일 위치: database/db_manager.py
# 목적: 데이터베이스 연결, 초기화 및 관리

import sqlite3
import logging
from pathlib import Path
from typing import Optional
import config

logger = logging.getLogger(__name__)


class DatabaseManager:
    """데이터베이스 연결 및 초기화 관리 클래스"""
    
    _instance = None
    _connection = None
    
    def __new__(cls):
        """싱글톤 패턴 구현"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """초기화"""
        if self._connection is None:
            self.connect()
    
    def connect(self) -> None:
        """데이터베이스 연결"""
        try:
            self._connection = sqlite3.connect(
                str(config.DATABASE_PATH),
                check_same_thread=False
            )
            self._connection.row_factory = sqlite3.Row
            logger.info(f"데이터베이스 연결 성공: {config.DATABASE_PATH}")
        except sqlite3.Error as e:
            logger.error(f"데이터베이스 연결 실패: {e}")
            raise
    
    def get_connection(self) -> sqlite3.Connection:
        """연결 객체 반환"""
        if self._connection is None:
            self.connect()
        return self._connection
    
    def initialize_database(self) -> None:
        """데이터베이스 초기화 (테이블 생성)"""
        try:
            schema_path = config.SCHEMA_PATH
            if not schema_path.exists():
                raise FileNotFoundError(f"스키마 파일을 찾을 수 없습니다: {schema_path}")
            
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            
            cursor = self._connection.cursor()
            cursor.executescript(schema_sql)
            self._connection.commit()
            
            logger.info("데이터베이스 초기화 완료")
        except Exception as e:
            logger.error(f"데이터베이스 초기화 실패: {e}")
            raise
    
    def execute_query(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """쿼리 실행 (SELECT, INSERT, UPDATE, DELETE)"""
        try:
            cursor = self._connection.cursor()
            cursor.execute(query, params)
            return cursor
        except sqlite3.Error as e:
            logger.error(f"쿼리 실행 실패: {query}, 에러: {e}")
            raise
    
    def execute_many(self, query: str, params_list: list) -> None:
        """다중 쿼리 실행"""
        try:
            cursor = self._connection.cursor()
            cursor.executemany(query, params_list)
            self._connection.commit()
        except sqlite3.Error as e:
            logger.error(f"다중 쿼리 실행 실패: {e}")
            self._connection.rollback()
            raise
    
    def commit(self) -> None:
        """트랜잭션 커밋"""
        try:
            self._connection.commit()
        except sqlite3.Error as e:
            logger.error(f"커밋 실패: {e}")
            raise
    
    def rollback(self) -> None:
        """트랜잭션 롤백"""
        try:
            self._connection.rollback()
        except sqlite3.Error as e:
            logger.error(f"롤백 실패: {e}")
            raise
    
    def close(self) -> None:
        """데이터베이스 연결 종료"""
        if self._connection:
            self._connection.close()
            self._connection = None
            logger.info("데이터베이스 연결 종료")
    
    def __enter__(self):
        """컨텍스트 매니저 진입"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """컨텍스트 매니저 종료"""
        if exc_type:
            self.rollback()
        else:
            self.commit()


# 전역 데이터베이스 매니저 인스턴스
db_manager = DatabaseManager()


def get_db_manager() -> DatabaseManager:
    """데이터베이스 매니저 인스턴스 반환"""
    return db_manager