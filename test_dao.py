# 2025-10-27 - Smart Vocab - DAO 테스트
# 📂 파일 위치: smart_vocab/test_dao.py
# 목적: Word DAO, Category DAO 테스트

from utils.logger import initialize_logging, get_logger
from database.db_manager import get_db_manager
from dao.word_dao import WordDAO
from dao.category_dao import CategoryDAO
from models.word import Word
from models.category import Category

def test_dao():
    """DAO 테스트"""
    
    # 로깅 초기화
    initialize_logging()
    logger = get_logger(__name__)
    
    # DB 초기화
    db = get_db_manager()
    db.initialize_database()
    
    print("=" * 60)
    print("DAO 테스트 시작")
    print("=" * 60)
    
    # 1. CategoryDAO 테스트
    print("\n1. CategoryDAO 테스트")
    category_dao = CategoryDAO()
    
    # 카테고리 추가
    test_category = Category(
        category_name="테스트 카테고리",
        description="DAO 테스트용 카테고리"
    )
    cat_id = category_dao.add_category(test_category)
    print(f"✓ 카테고리 추가 성공: ID {cat_id}")
    
    # 카테고리 조회
    categories = category_dao.get_all_categories()
    print(f"✓ 전체 카테고리 개수: {len(categories)}")
    for cat in categories:
        print(f"  - {cat.category_name} (ID: {cat.category_id})")
    
    # 2. WordDAO 테스트
    print("\n2. WordDAO 테스트")
    word_dao = WordDAO()
    
    # 단어 추가
    test_word = Word(
        category_id=cat_id,
        english_word="test",
        korean_meaning="테스트",
        part_of_speech="명사",
        difficulty_level="쉬움"
    )
    word_id = word_dao.add_word(test_word)
    print(f"✓ 단어 추가 성공: ID {word_id}")
    
    # 단어 조회
    word = word_dao.get_word_by_id(word_id)
    print(f"✓ 단어 조회 성공: {word.english_word} - {word.korean_meaning}")
    
    # 단어 검색
    results = word_dao.search_words("test")
    print(f"✓ 검색 결과: {len(results)}개")
    
    # 단어 수정
    word.korean_meaning = "시험"
    word_dao.update_word(word)
    updated = word_dao.get_word_by_id(word_id)
    print(f"✓ 단어 수정 성공: {updated.korean_meaning}")
    
    # 전체 단어 개수
    total = word_dao.get_word_count()
    print(f"✓ 전체 단어 개수: {total}개")
    
    print("\n" + "=" * 60)
    print("✅ 모든 DAO 테스트 완료!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_dao()
        input("\n계속하려면 Enter를 누르세요...")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        input("\n계속하려면 Enter를 누르세요...")