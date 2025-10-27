# 2025-10-27 - Smart Vocab - Base DAO
# 📂 파일 위치: smart_vocab/dao/base_dao.py
# 목적: 공통 DAO 기능 제공

import logging
from typing import List, Optional, Any
from database.db_manager import get_db_manager
from utils.exceptions import DatabaseError

logger = logging.getLogger(__name__)


class BaseDAO:
    """모든 DAO의 부모 클래스"""
    
    def __init__(self):
        self.db = get_db_manager()
    
    def execute_query(self, query: str, params: tuple = ()) -> Any:
        """
        쿼리 실행
        
        Args:
            query: SQL 쿼리문
            params: 쿼리 파라미터
        
        Returns:
            cursor 객체
        
        Raises:
            DatabaseError: 쿼리 실행 실패
        """
        try:
            return self.db.execute_query(query, params)
        except Exception as e:
            logger.error(f"쿼리 실행 오류: {query}, 파라미터: {params}, 에러: {e}")
            raise DatabaseError(f"데이터베이스 쿼리 실행 실패: {str(e)}")
    
    def fetch_one(self, query: str, params: tuple = ()) -> Optional[Any]:
        """
        단일 행 조회
        
        Args:
            query: SQL 쿼리문
            params: 쿼리 파라미터
        
        Returns:
            조회된 행 또는 None
        """
        cursor = self.execute_query(query, params)
        return cursor.fetchone()
    
    def fetch_all(self, query: str, params: tuple = ()) -> List[Any]:
        """
        전체 행 조회
        
        Args:
            query: SQL 쿼리문
            params: 쿼리 파라미터
        
        Returns:
            조회된 행 리스트
        """
        cursor = self.execute_query(query, params)
        return cursor.fetchall()
    
    def insert(self, query: str, params: tuple = ()) -> int:
        """
        데이터 삽입
        
        Args:
            query: INSERT 쿼리문
            params: 쿼리 파라미터
        
        Returns:
            생성된 행의 ID (lastrowid)
        """
        try:
            cursor = self.execute_query(query, params)
            self.db.commit()
            return cursor.lastrowid
        except Exception as e:
            self.db.rollback()
            logger.error(f"데이터 삽입 오류: {e}")
            raise DatabaseError(f"데이터 삽입 실패: {str(e)}")
    
    def update(self, query: str, params: tuple = ()) -> int:
        """
        데이터 수정
        
        Args:
            query: UPDATE 쿼리문
            params: 쿼리 파라미터
        
        Returns:
            영향받은 행의 수
        """
        try:
            cursor = self.execute_query(query, params)
            self.db.commit()
            return cursor.rowcount
        except Exception as e:
            self.db.rollback()
            logger.error(f"데이터 수정 오류: {e}")
            raise DatabaseError(f"데이터 수정 실패: {str(e)}")
    
    def delete(self, query: str, params: tuple = ()) -> int:
        """
        데이터 삭제
        
        Args:
            query: DELETE 쿼리문
            params: 쿼리 파라미터
        
        Returns:
            삭제된 행의 수
        """
        try:
            cursor = self.execute_query(query, params)
            self.db.commit()
            return cursor.rowcount
        except Exception as e:
            self.db.rollback()
            logger.error(f"데이터 삭제 오류: {e}")
            raise DatabaseError(f"데이터 삭제 실패: {str(e)}")
    
    def exists(self, query: str, params: tuple = ()) -> bool:
        """
        데이터 존재 여부 확인
        
        Args:
            query: SELECT 쿼리문
            params: 쿼리 파라미터
        
        Returns:
            존재 여부
        """
        result = self.fetch_one(query, params)
        return result is not None