# 2025-10-27 - Smart Vocab - 커스텀 예외 클래스
# 파일 위치: utils/exceptions.py
# 목적: 애플리케이션에서 사용할 커스텀 예외 정의

class VocabError(Exception):
    """단어장 프로그램 기본 예외 클래스"""
    
    def __init__(self, message: str = "단어장 프로그램 오류가 발생했습니다."):
        self.message = message
        super().__init__(self.message)


class DatabaseError(VocabError):
    """데이터베이스 관련 예외"""
    
    def __init__(self, message: str = "데이터베이스 오류가 발생했습니다."):
        super().__init__(message)


class ValidationError(VocabError):
    """데이터 검증 관련 예외"""
    
    def __init__(self, message: str = "입력 데이터가 유효하지 않습니다."):
        super().__init__(message)


class FileProcessError(VocabError):
    """파일 처리 관련 예외"""
    
    def __init__(self, message: str = "파일 처리 중 오류가 발생했습니다."):
        super().__init__(message)


class DuplicateWordError(ValidationError):
    """중복 단어 예외"""
    
    def __init__(self, word: str = "", category: str = ""):
        message = f"'{word}' 단어가 '{category}' 카테고리에 이미 존재합니다."
        super().__init__(message)


class WordNotFoundError(VocabError):
    """단어를 찾을 수 없는 예외"""
    
    def __init__(self, word_id: int = None):
        if word_id:
            message = f"단어 ID {word_id}를 찾을 수 없습니다."
        else:
            message = "단어를 찾을 수 없습니다."
        super().__init__(message)


class CategoryNotFoundError(VocabError):
    """카테고리를 찾을 수 없는 예외"""
    
    def __init__(self, category_id: int = None):
        if category_id:
            message = f"카테고리 ID {category_id}를 찾을 수 없습니다."
        else:
            message = "카테고리를 찾을 수 없습니다."
        super().__init__(message)