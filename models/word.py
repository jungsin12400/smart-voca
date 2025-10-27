# 2025-10-27 - Smart Vocab - Word 엔티티 모델
# 📂 파일 위치: smart_vocab/models/word.py
# 목적: 단어 데이터 구조 정의

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Word:
    """단어 엔티티 클래스"""
    
    word_id: Optional[int] = None
    category_id: int = None
    english_word: str = ""
    korean_meaning: str = ""
    part_of_speech: Optional[str] = None
    example_sentence: Optional[str] = None
    pronunciation: Optional[str] = None
    difficulty_level: Optional[str] = None  # '쉬움', '보통', '어려움'
    memo: Optional[str] = None
    is_favorite: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """딕셔너리로 변환"""
        return {
            'word_id': self.word_id,
            'category_id': self.category_id,
            'english_word': self.english_word,
            'korean_meaning': self.korean_meaning,
            'part_of_speech': self.part_of_speech,
            'example_sentence': self.example_sentence,
            'pronunciation': self.pronunciation,
            'difficulty_level': self.difficulty_level,
            'memo': self.memo,
            'is_favorite': self.is_favorite,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Word':
        """딕셔너리로부터 생성"""
        return cls(
            word_id=data.get('word_id'),
            category_id=data.get('category_id'),
            english_word=data.get('english_word', ''),
            korean_meaning=data.get('korean_meaning', ''),
            part_of_speech=data.get('part_of_speech'),
            example_sentence=data.get('example_sentence'),
            pronunciation=data.get('pronunciation'),
            difficulty_level=data.get('difficulty_level'),
            memo=data.get('memo'),
            is_favorite=data.get('is_favorite', False),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )
    
    @classmethod
    def from_db_row(cls, row) -> 'Word':
        """데이터베이스 Row로부터 생성"""
        if row is None:
            return None
        return cls(
            word_id=row['word_id'],
            category_id=row['category_id'],
            english_word=row['english_word'],
            korean_meaning=row['korean_meaning'],
            part_of_speech=row['part_of_speech'],
            example_sentence=row['example_sentence'],
            pronunciation=row['pronunciation'],
            difficulty_level=row['difficulty_level'],
            memo=row['memo'],
            is_favorite=bool(row['is_favorite']),
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )
    
    def validate(self) -> tuple[bool, str]:
        """
        데이터 유효성 검증
        
        Returns:
            (유효여부, 오류메시지)
        """
        if not self.english_word or not self.english_word.strip():
            return False, "영어 단어를 입력해주세요."
        
        if not self.korean_meaning or not self.korean_meaning.strip():
            return False, "한글 뜻을 입력해주세요."
        
        if self.category_id is None:
            return False, "카테고리를 선택해주세요."
        
        if self.difficulty_level and self.difficulty_level not in ['쉬움', '보통', '어려움']:
            return False, "난이도는 '쉬움', '보통', '어려움' 중 하나여야 합니다."
        
        return True, ""
    
    def __str__(self) -> str:
        """문자열 표현"""
        return f"Word(id={self.word_id}, {self.english_word} - {self.korean_meaning})"