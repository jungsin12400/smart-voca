# 2025-10-27 - Smart Vocab - Category DAO
# 📂 파일 위치: smart_vocab/dao/category_dao.py
# 목적: 카테고리 데이터 접근 계층

import logging
from typing import List, Optional
from dao.base_dao import BaseDAO
from models.category import Category
from utils.exceptions import CategoryNotFoundError, ValidationError

logger = logging.getLogger(__name__)


class CategoryDAO(BaseDAO):
    """카테고리 관련 데이터베이스 작업"""
    
    def add_category(self, category: Category) -> int:
        """
        카테고리 추가
        
        Args:
            category: Category 객체
        
        Returns:
            생성된 category_id
        
        Raises:
            ValidationError: 중복 카테고리명
        """
        # 중복 체크
        if self.check_duplicate(category.category_name):
            raise ValidationError(f"'{category.category_name}' 카테고리가 이미 존재합니다.")
        
        query = """
INSERT INTO word_categories (category_name, description)
VALUES (?, ?)
"""
        params = (category.category_name, category.description)
        
        category_id = self.insert(query, params)
        logger.info(f"카테고리 추가 성공: {category.category_name} (ID: {category_id})")
        return category_id
    
    def get_category_by_id(self, category_id: int) -> Optional[Category]:
        """
        카테고리 ID로 조회
        
        Args:
            category_id: 카테고리 ID
        
        Returns:
            Category 객체 또는 None
        """
        query = "SELECT * FROM word_categories WHERE category_id = ?"
        row = self.fetch_one(query, (category_id,))
        return Category.from_db_row(row) if row else None
    
    def get_category_by_name(self, category_name: str) -> Optional[Category]:
        """
        카테고리 이름으로 조회
        
        Args:
            category_name: 카테고리 이름
        
        Returns:
            Category 객체 또는 None
        """
        query = "SELECT * FROM word_categories WHERE category_name = ?"
        row = self.fetch_one(query, (category_name,))
        return Category.from_db_row(row) if row else None
    
    def get_all_categories(self) -> List[Category]:
        """
        전체 카테고리 조회
        
        Returns:
            Category 객체 리스트
        """
        query = "SELECT * FROM word_categories ORDER BY category_name"
        rows = self.fetch_all(query)
        return [Category.from_db_row(row) for row in rows]
    
    def update_category(self, category: Category) -> bool:
        """
        카테고리 수정
        
        Args:
            category: 수정할 Category 객체 (category_id 필수)
        
        Returns:
            수정 성공 여부
        
        Raises:
            CategoryNotFoundError: 카테고리를 찾을 수 없음
        """
        if not category.category_id:
            raise CategoryNotFoundError()
        
        # 기존 카테고리 존재 확인
        if not self.get_category_by_id(category.category_id):
            raise CategoryNotFoundError(category.category_id)
        
        query = """
UPDATE word_categories SET
    category_name = ?,
    description = ?
WHERE category_id = ?
"""
        params = (
            category.category_name,
            category.description,
            category.category_id
        )
        
        rows_affected = self.update(query, params)
        success = rows_affected > 0
        if success:
            logger.info(f"카테고리 수정 성공: {category.category_name} (ID: {category.category_id})")
        return success
    
    def delete_category(self, category_id: int) -> bool:
        """
        카테고리 삭제 (CASCADE로 해당 카테고리의 단어도 삭제됨)
        
        Args:
            category_id: 카테고리 ID
        
        Returns:
            삭제 성공 여부
        """
        # 기본 카테고리는 삭제 불가
        category = self.get_category_by_id(category_id)
        if category and category.category_name == '미분류':
            raise ValidationError("기본 카테고리는 삭제할 수 없습니다.")
        
        query = "DELETE FROM word_categories WHERE category_id = ?"
        rows_affected = self.delete(query, (category_id,))
        success = rows_affected > 0
        if success:
            logger.info(f"카테고리 삭제 성공: ID {category_id}")
        return success
    
    def check_duplicate(self, category_name: str, exclude_id: int = None) -> bool:
        """
        중복 카테고리명 체크
        
        Args:
            category_name: 카테고리 이름
            exclude_id: 제외할 카테고리 ID (수정 시 사용)
        
        Returns:
            중복 여부
        """
        if exclude_id:
            query = """
SELECT COUNT(*) as cnt FROM word_categories 
WHERE category_name = ? AND category_id != ?
"""
            params = (category_name, exclude_id)
        else:
            query = "SELECT COUNT(*) as cnt FROM word_categories WHERE category_name = ?"
            params = (category_name,)
        
        row = self.fetch_one(query, params)
        return row['cnt'] > 0 if row else False
    
    def get_category_word_count(self, category_id: int) -> int:
        """
        특정 카테고리의 단어 개수
        
        Args:
            category_id: 카테고리 ID
        
        Returns:
            단어 개수
        """
        query = "SELECT COUNT(*) as cnt FROM words WHERE category_id = ?"
        row = self.fetch_one(query, (category_id,))
        return row['cnt'] if row else 0
    
    def get_default_category_id(self) -> int:
        """
        기본 카테고리('미분류') ID 반환
        
        Returns:
            기본 카테고리 ID
        """
        category = self.get_category_by_name('미분류')
        if not category:
            # 기본 카테고리가 없으면 생성
            default_category = Category(category_name='미분류', description='기본 카테고리')
            return self.add_category(default_category)
        return category.category_id