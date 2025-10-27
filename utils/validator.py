import re
from typing import Tuple
class Validator:
    """입력 데이터 검증 클래스"""

# 정규 표현식 패턴
ENGLISH_PATTERN = re.compile(r'^[a-zA-Z\s\-\'\.]+$')  # 영어, 공백, 하이픈, 아포스트로피, 점
KOREAN_PATTERN = re.compile(r'[가-힣]')  # 한글 포함 여부

# 허용되는 난이도 값
VALID_DIFFICULTIES = ['쉬움', '보통', '어려움']

# 허용되는 품사 값
VALID_PARTS_OF_SPEECH = ['명사', '동사', '형용사', '부사', '전치사', '접속사', '감탄사', '대명사']

@staticmethod
def validate_english_word(word: str) -> Tuple[bool, str]:
    """
    영어 단어 검증
    
    Args:
        word: 검증할 영어 단어
    
    Returns:
        (유효여부, 오류메시지)
    """
    if not word or not word.strip():
        return False, "영어 단어를 입력해주세요."
    
    word = word.strip()
    
    if len(word) > 100:
        return False, "영어 단어는 100자 이하로 입력해주세요."
    
    if not Validator.ENGLISH_PATTERN.match(word):
        return False, "영어 단어는 알파벳, 공백, 하이픈(-), 아포스트로피(')만 사용할 수 있습니다."
    
    return True, ""

@staticmethod
def validate_korean_meaning(meaning: str) -> Tuple[bool, str]:
    """
    한글 뜻 검증
    
    Args:
        meaning: 검증할 한글 뜻
    
    Returns:
        (유효여부, 오류메시지)
    """
    if not meaning or not meaning.strip():
        return False, "한글 뜻을 입력해주세요."
    
    meaning = meaning.strip()
    
    if len(meaning) > 200:
        return False, "한글 뜻은 200자 이하로 입력해주세요."
    
    # 한글이 하나라도 포함되어 있는지 확인
    if not Validator.KOREAN_PATTERN.search(meaning):
        return False, "한글 뜻에는 한글이 포함되어야 합니다."
    
    return True, ""

@staticmethod
def validate_difficulty(difficulty: str) -> Tuple[bool, str]:
    """
    난이도 검증
    
    Args:
        difficulty: 검증할 난이도
    
    Returns:
        (유효여부, 오류메시지)
    """
    if not difficulty:
        return True, ""  # 난이도는 선택사항
    
    if difficulty not in Validator.VALID_DIFFICULTIES:
        return False, f"난이도는 {', '.join(Validator.VALID_DIFFICULTIES)} 중 하나여야 합니다."
    
    return True, ""

@staticmethod
def validate_part_of_speech(pos: str) -> Tuple[bool, str]:
    """
    품사 검증
    
    Args:
        pos: 검증할 품사
    
    Returns:
        (유효여부, 오류메시지)
    """
    if not pos:
        return True, ""  # 품사는 선택사항
    
    if pos not in Validator.VALID_PARTS_OF_SPEECH:
        return False, f"품사는 {', '.join(Validator.VALID_PARTS_OF_SPEECH)} 중 하나여야 합니다."
    
    return True, ""

@staticmethod
def validate_category_name(name: str) -> Tuple[bool, str]:
    """
    카테고리 이름 검증
    
    Args:
        name: 검증할 카테고리 이름
    
    Returns:
        (유효여부, 오류메시지)
    """
    if not name or not name.strip():
        return False, "카테고리 이름을 입력해주세요."
    
    name = name.strip()
    
    if len(name) > 50:
        return False, "카테고리 이름은 50자 이하로 입력해주세요."
    
    # 특수문자 제한 (알파벳, 한글, 숫자, 공백, 하이픈만 허용)
    if not re.match(r'^[a-zA-Z가-힣0-9\s\-]+$', name):
        return False, "카테고리 이름은 한글, 영어, 숫자, 공백, 하이픈(-)만 사용할 수 있습니다."
    
    return True, ""

@staticmethod
def normalize_string(text: str) -> str:
    """
    문자열 정규화 (앞뒤 공백 제거, 중간 공백 단일화)
    
    Args:
        text: 정규화할 문자열
    
    Returns:
        정규화된 문자열
    """
    if not text:
        return ""
    
    # 앞뒤 공백 제거
    text = text.strip()
    
    # 연속된 공백을 하나로
    text = re.sub(r'\s+', ' ', text)
    
    return text

@staticmethod
def validate_text_length(text: str, max_length: int, field_name: str) -> Tuple[bool, str]:
    """
    텍스트 길이 검증
    
    Args:
        text: 검증할 텍스트
        max_length: 최대 길이
        field_name: 필드 이름
    
    Returns:
        (유효여부, 오류메시지)
    """
    if text and len(text) > max_length:
        return False, f"{field_name}은(는) {max_length}자 이하로 입력해주세요."
    
    return True, ""