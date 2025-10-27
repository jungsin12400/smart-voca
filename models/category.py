# 2025-10-27 - Smart Vocab - Category 엔티티 모델
# 📂 파일 위치: smart_vocab/models/category.py
# 목적: 카테고리 데이터 구조 정의

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Category:
    """카테고리 엔티티 클래스"""
    
    category_id: Optional[int] = None
    category_name: str = ""
    description: Optional[str] = None
    created_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """딕셔너리로 변환"""
        return {
            'category_id': self.category_id,
            'category_name': self.category_name,
            'description': self.description,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Category':
        """딕셔너리로부터 생성"""
        return cls(
            category_id=data.get('category_id'),
            category_name=data.get('category_name', ''),
            description=data.get('description'),
            created_at=data.get('created_at')
        )
    
    @classmethod
    def from_db_row(cls, row) -> 'Category':
        """데이터베이스 Row로부터 생성"""
        if row is None:
            return None
        return cls(
            category_id=row['category_id'],
            category_name=row['category_name'],
            description=row['description'],
            created_at=row['created_at']
        )
    
    def validate(self) -> tuple[bool, str]:
        """
        데이터 유효성 검증
        
        Returns:
            (유효여부, 오류메시지)
        """
        if not self.category_name or not self.category_name.strip():
            return False, "카테고리 이름을 입력해주세요."
        
        if len(self.category_name) > 50:
            return False, "카테고리 이름은 50자 이하로 입력해주세요."
        
        return True, ""
    
    def __str__(self) -> str:
        """문자열 표현"""
        return f"Category(id={self.category_id}, {self.category_name})"