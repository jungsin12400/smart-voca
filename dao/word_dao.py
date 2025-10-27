# 2025-10-27 - Smart Vocab - Word DAO
# 📂 파일 위치: smart_vocab/dao/word_dao.py
# 목적: 단어 데이터 접근 계층

import logging
from typing import List, Optional
from datetime import datetime
from dao.base_dao import BaseDAO
from models.word import Word
from utils.exceptions import DuplicateWordError, WordNotFoundError

logger = logging.getLogger(__name__)


class WordDAO(BaseDAO):
    """단어 관련 데이터베이스 작업"""
    
    def add_word(self, word: Word) -> int:
        """
        단어 추가
        
        Args:
            word: Word 객체
        
        Returns:
            생성된 word_id
        
        Raises:
            DuplicateWordError: 중복 단어
        """
        # 중복 체크 (같은 카테고리 내)
        if self.check_duplicate(word.english_word, word.category_id):
            raise DuplicateWordError(word.english_word, 
                                    self._get_category_name(word.category_id))
        
        query = """
INSERT INTO words (
    category_id, english_word, korean_meaning, part_of_speech,
    example_sentence, pronunciation, difficulty_level, memo, is_favorite
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
"""
        params = (
            word.category_id,
            word.english_word,
            word.korean_meaning,
            word.part_of_speech,
            word.example_sentence,
            word.pronunciation,
            word.difficulty_level,
            word.memo,
            1 if word.is_favorite else 0
        )
        
        word_id = self.insert(query, params)
        logger.info(f"단어 추가 성공: {word.english_word} (ID: {word_id})")
        return word_id
    
    def get_word_by_id(self, word_id: int) -> Optional[Word]:
        """
        단어 ID로 조회
        
        Args:
            word_id: 단어 ID
        
        Returns:
            Word 객체 또는 None
        """
        query = "SELECT * FROM words WHERE word_id = ?"
        row = self.fetch_one(query, (word_id,))
        return Word.from_db_row(row) if row else None
    
    def get_all_words(self) -> List[Word]:
        """
        전체 단어 조회
        
        Returns:
            Word 객체 리스트
        """
        query = "SELECT * FROM words ORDER BY created_at DESC"
        rows = self.fetch_all(query)
        return [Word.from_db_row(row) for row in rows]
    
    def get_words_by_category(self, category_id: int) -> List[Word]:
        """
        카테고리별 단어 조회
        
        Args:
            category_id: 카테고리 ID
        
        Returns:
            Word 객체 리스트
        """
        query = "SELECT * FROM words WHERE category_id = ? ORDER BY created_at DESC"
        rows = self.fetch_all(query, (category_id,))
        return [Word.from_db_row(row) for row in rows]
    
    def search_words(self, keyword: str) -> List[Word]:
        """
        단어 검색 (영어단어, 한글뜻)
        
        Args:
            keyword: 검색 키워드
        
        Returns:
            Word 객체 리스트
        """
        query = """
SELECT * FROM words 
WHERE english_word LIKE ? OR korean_meaning LIKE ?
ORDER BY created_at DESC
"""
        search_pattern = f"%{keyword}%"
        rows = self.fetch_all(query, (search_pattern, search_pattern))
        return [Word.from_db_row(row) for row in rows]
    
    def update_word(self, word: Word) -> bool:
        """
        단어 수정
        
        Args:
            word: 수정할 Word 객체 (word_id 필수)
        
        Returns:
            수정 성공 여부
        
        Raises:
            WordNotFoundError: 단어를 찾을 수 없음
        """
        if not word.word_id:
            raise WordNotFoundError()
        
        # 기존 단어 존재 확인
        if not self.get_word_by_id(word.word_id):
            raise WordNotFoundError(word.word_id)
        
        query = """
UPDATE words SET
    category_id = ?,
    english_word = ?,
    korean_meaning = ?,
    part_of_speech = ?,
    example_sentence = ?,
    pronunciation = ?,
    difficulty_level = ?,
    memo = ?,
    is_favorite = ?,
    updated_at = CURRENT_TIMESTAMP
WHERE word_id = ?
"""
        params = (
            word.category_id,
            word.english_word,
            word.korean_meaning,
            word.part_of_speech,
            word.example_sentence,
            word.pronunciation,
            word.difficulty_level,
            word.memo,
            1 if word.is_favorite else 0,
            word.word_id
        )
        
        rows_affected = self.update(query, params)
        success = rows_affected > 0
        if success:
            logger.info(f"단어 수정 성공: {word.english_word} (ID: {word.word_id})")
        return success
    
    def delete_word(self, word_id: int) -> bool:
        """
        단어 삭제
        
        Args:
            word_id: 단어 ID
        
        Returns:
            삭제 성공 여부
        """
        query = "DELETE FROM words WHERE word_id = ?"
        rows_affected = self.delete(query, (word_id,))
        success = rows_affected > 0
        if success:
            logger.info(f"단어 삭제 성공: ID {word_id}")
        return success
    
    def check_duplicate(self, english_word: str, category_id: int, 
                       exclude_word_id: int = None) -> bool:
        """
        중복 단어 체크 (같은 카테고리 내)
        
        Args:
            english_word: 영어 단어
            category_id: 카테고리 ID
            exclude_word_id: 제외할 단어 ID (수정 시 사용)
        
        Returns:
            중복 여부
        """
        if exclude_word_id:
            query = """
SELECT COUNT(*) as cnt FROM words 
WHERE english_word = ? AND category_id = ? AND word_id != ?
"""
            params = (english_word, category_id, exclude_word_id)
        else:
            query = """
SELECT COUNT(*) as cnt FROM words 
WHERE english_word = ? AND category_id = ?
"""
            params = (english_word, category_id)
        
        row = self.fetch_one(query, params)
        return row['cnt'] > 0 if row else False
    
    def get_favorite_words(self) -> List[Word]:
        """
        즐겨찾기 단어 조회
        
        Returns:
            Word 객체 리스트
        """
        query = "SELECT * FROM words WHERE is_favorite = 1 ORDER BY created_at DESC"
        rows = self.fetch_all(query)
        return [Word.from_db_row(row) for row in rows]
    
    def toggle_favorite(self, word_id: int) -> bool:
        """
        즐겨찾기 토글
        
        Args:
            word_id: 단어 ID
        
        Returns:
            성공 여부
        """
        query = """
UPDATE words SET 
    is_favorite = NOT is_favorite,
    updated_at = CURRENT_TIMESTAMP
WHERE word_id = ?
"""
        rows_affected = self.update(query, (word_id,))
        return rows_affected > 0
    
    def get_word_count(self) -> int:
        """
        전체 단어 개수
        
        Returns:
            단어 개수
        """
        query = "SELECT COUNT(*) as cnt FROM words"
        row = self.fetch_one(query)
        return row['cnt'] if row else 0
    
    def _get_category_name(self, category_id: int) -> str:
        """카테고리 이름 조회 (내부용)"""
        query = "SELECT category_name FROM word_categories WHERE category_id = ?"
        row = self.fetch_one(query, (category_id,))
        return row['category_name'] if row else "알 수 없음"