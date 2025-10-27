import unittest
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db_manager import DatabaseManager
from services.word_service import WordService
from services.category_service import CategoryService
from utils.validator import Validator
from utils.exceptions import ValidationError, DuplicateWordError
class TestValidator(unittest.TestCase):
    """Validator 테스트"""

def test_01_validate_english_word(self):
    """영어 단어 검증 테스트"""
    print("\n[TEST 1] 영어 단어 검증")
    
    # 정상 케이스
    valid, msg = Validator.validate_english_word("apple")
    self.assertTrue(valid)
    print(f"✓ 'apple' 검증 통과")
    
    valid, msg = Validator.validate_english_word("ice-cream")
    self.assertTrue(valid)
    print(f"✓ 'ice-cream' 검증 통과")
    
    valid, msg = Validator.validate_english_word("don't")
    self.assertTrue(valid)
    print(f"✓ \"don't\" 검증 통과")
    
    # 비정상 케이스
    valid, msg = Validator.validate_english_word("")
    self.assertFalse(valid)
    print(f"✓ 빈 문자열 검증 실패: {msg}")
    
    valid, msg = Validator.validate_english_word("사과")
    self.assertFalse(valid)
    print(f"✓ 한글 입력 검증 실패: {msg}")

def test_02_validate_korean_meaning(self):
    """한글 뜻 검증 테스트"""
    print("\n[TEST 2] 한글 뜻 검증")
    
    # 정상 케이스
    valid, msg = Validator.validate_korean_meaning("사과")
    self.assertTrue(valid)
    print(f"✓ '사과' 검증 통과")
    
    valid, msg = Validator.validate_korean_meaning("사과, 과일")
    self.assertTrue(valid)
    print(f"✓ '사과, 과일' 검증 통과")
    
    # 비정상 케이스
    valid, msg = Validator.validate_korean_meaning("")
    self.assertFalse(valid)
    print(f"✓ 빈 문자열 검증 실패: {msg}")
    
    valid, msg = Validator.validate_korean_meaning("apple")
    self.assertFalse(valid)
    print(f"✓ 한글 없음 검증 실패: {msg}")

def test_03_validate_difficulty(self):
    """난이도 검증 테스트"""
    print("\n[TEST 3] 난이도 검증")
    
    valid, msg = Validator.validate_difficulty("쉬움")
    self.assertTrue(valid)
    print(f"✓ '쉬움' 검증 통과")
    
    valid, msg = Validator.validate_difficulty("보통")
    self.assertTrue(valid)
    print(f"✓ '보통' 검증 통과")
    
    valid, msg = Validator.validate_difficulty("어려움")
    self.assertTrue(valid)
    print(f"✓ '어려움' 검증 통과")
    
    valid, msg = Validator.validate_difficulty("매우어려움")
    self.assertFalse(valid)
    print(f"✓ '매우어려움' 검증 실패: {msg}")

def test_04_normalize_string(self):
    """문자열 정규화 테스트"""
    print("\n[TEST 4] 문자열 정규화")
    
    result = Validator.normalize_string("  apple  ")
    self.assertEqual(result, "apple")
    print(f"✓ 앞뒤 공백 제거: '{result}'")
    
    result = Validator.normalize_string("ice    cream")
    self.assertEqual(result, "ice cream")
    print(f"✓ 중간 공백 단일화: '{result}'")

class TestCategoryService(unittest.TestCase):
    """CategoryService 테스트"""

@classmethod
def setUpClass(cls):
    """테스트 시작 전 실행"""
    cls.test_db_path = 'test_service_vocab.db'
    cls.db_manager = DatabaseManager(cls.test_db_path)
    cls.db_manager.initialize_database()
    print(f"\n테스트 DB 생성: {cls.test_db_path}")

@classmethod
def tearDownClass(cls):
    """테스트 종료 후 실행"""
    cls.db_manager.close()
    if os.path.exists(cls.test_db_path):
        os.remove(cls.test_db_path)
        print(f"테스트 DB 삭제: {cls.test_db_path}")

def setUp(self):
    """각 테스트 메서드 실행 전"""
    self.conn = self.db_manager.get_connection()
    self.category_service = CategoryService(self.conn)

def tearDown(self):
    """각 테스트 메서드 실행 후"""
    self.conn.execute("DELETE FROM word_categories WHERE category_name != '미분류'")
    self.conn.commit()

def test_01_add_category(self):
    """카테고리 추가 테스트"""
    print("\n[TEST 5] 카테고리 추가")
    
    category_id = self.category_service.add_category("토익", "토익 단어장")
    self.assertIsNotNone(category_id)
    self.assertGreater(category_id, 0)
    print(f"✓ 카테고리 추가 성공: ID={category_id}")

def test_02_add_category_validation_error(self):
    """카테고리 검증 오류 테스트"""
    print("\n[TEST 6] 카테고리 검증 오류")
    
    with self.assertRaises(ValidationError):
        self.category_service.add_category("")
    print(f"✓ 빈 카테고리 이름 검증 실패")
    
    with self.assertRaises(ValidationError):
        self.category_service.add_category("!@#$%")
    print(f"✓ 특수문자 카테고리 이름 검증 실패")

def test_03_get_all_categories(self):
    """전체 카테고리 조회 테스트"""
    print("\n[TEST 7] 전체 카테고리 조회")
    
    self.category_service.add_category("토익")
    self.category_service.add_category("토플")
    
    categories = self.category_service.get_all_categories()
    self.assertGreaterEqual(len(categories), 2)
    print(f"✓ 카테고리 수: {len(categories)}개")

def test_04_get_categories_with_word_count(self):
    """카테고리별 단어 수 조회 테스트"""
    print("\n[TEST 8] 카테고리별 단어 수")
    
    category_id = self.category_service.add_category("테스트")
    
    result = self.category_service.get_categories_with_word_count()
    self.assertIsInstance(result, list)
    print(f"✓ 카테고리 정보: {len(result)}개")

class TestWordService(unittest.TestCase):
    """WordService 테스트"""

@classmethod
def setUpClass(cls):
    """테스트 시작 전 실행"""
    cls.test_db_path = 'test_word_service_vocab.db'
    cls.db_manager = DatabaseManager(cls.test_db_path)
    cls.db_manager.initialize_database()
    print(f"\n테스트 DB 생성: {cls.test_db_path}")

@classmethod
def tearDownClass(cls):
    """테스트 종료 후 실행"""
    cls.db_manager.close()
    if os.path.exists(cls.test_db_path):
        os.remove(cls.test_db_path)
        print(f"테스트 DB 삭제: {cls.test_db_path}")

def setUp(self):
    """각 테스트 메서드 실행 전"""
    self.conn = self.db_manager.get_connection()
    self.word_service = WordService(self.conn)
    self.category_service = CategoryService(self.conn)
    
    # 테스트용 카테고리 생성
    self.category_id = self.category_service.add_category("테스트")

def tearDown(self):
    """각 테스트 메서드 실행 후"""
    self.conn.execute("DELETE FROM words")
    self.conn.execute("DELETE FROM word_categories WHERE category_name != '미분류'")
    self.conn.commit()

def test_01_add_word(self):
    """단어 추가 테스트"""
    print("\n[TEST 9] 단어 추가")
    
    word_id = self.word_service.add_word(
        category_id=self.category_id,
        english_word="apple",
        korean_meaning="사과",
        part_of_speech="명사",
        difficulty_level="쉬움"
    )
    
    self.assertIsNotNone(word_id)
    self.assertGreater(word_id, 0)
    print(f"✓ 단어 추가 성공: ID={word_id}")

def test_02_add_word_validation_error(self):
    """단어 검증 오류 테스트"""
    print("\n[TEST 10] 단어 검증 오류")
    
    # 영어 단어 없음
    with self.assertRaises(ValidationError):
        self.word_service.add_word(
            category_id=self.category_id,
            english_word="",
            korean_meaning="사과"
        )
    print(f"✓ 빈 영어 단어 검증 실패")
    
    # 한글 뜻 없음
    with self.assertRaises(ValidationError):
        self.word_service.add_word(
            category_id=self.category_id,
            english_word="apple",
            korean_meaning=""
        )
    print(f"✓ 빈 한글 뜻 검증 실패")
    
    # 잘못된 난이도
    with self.assertRaises(ValidationError):
        self.word_service.add_word(
            category_id=self.category_id,
            english_word="apple",
            korean_meaning="사과",
            difficulty_level="엄청어려움"
        )
    print(f"✓ 잘못된 난이도 검증 실패")

def test_03_duplicate_word(self):
    """중복 단어 테스트"""
    print("\n[TEST 11] 중복 단어 방지")
    
    # 첫 번째 단어 추가
    self.word_service.add_word(
        category_id=self.category_id,
        english_word="duplicate",
        korean_meaning="중복"
    )
    
    # 같은 카테고리에 같은 단어 추가 시도
    with self.assertRaises(DuplicateWordError):
        self.word_service.add_word(
            category_id=self.category_id,
            english_word="duplicate",
            korean_meaning="중복2"
        )
    print(f"✓ 중복 단어 방지 성공")

def test_04_search_words(self):
    """단어 검색 테스트"""
    print("\n[TEST 12] 단어 검색")
    
    # 테스트 단어 추가
    self.word_service.add_word(self.category_id, "apple", "사과")
    self.word_service.add_word(self.category_id, "application", "응용프로그램")
    self.word_service.add_word(self.category_id, "banana", "바나나")
    
    # 영어 검색
    results = self.word_service.search_words("app")
    self.assertEqual(len(results), 2)
    print(f"✓ 'app' 검색 결과: {len(results)}개")
    
    # 한글 검색
    results = self.word_service.search_words("사과")
    self.assertEqual(len(results), 1)
    print(f"✓ '사과' 검색 결과: {len(results)}개")

def test_05_update_word(self):
    """단어 수정 테스트"""
    print("\n[TEST 13] 단어 수정")
    
    # 단어 추가
    word_id = self.word_service.add_word(
        category_id=self.category_id,
        english_word="test",
        korean_meaning="테스트"
    )
    
    # 단어 수정
    success = self.word_service.update_word(
        word_id=word_id,
        category_id=self.category_id,
        english_word="test",
        korean_meaning="테스트(수정됨)",
        memo="수정 완료"
    )
    
    self.assertTrue(success)
    
    # 수정 확인
    word = self.word_service.get_word_by_id(word_id)
    self.assertEqual(word.korean_meaning, "테스트(수정됨)")
    self.assertEqual(word.memo, "수정 완료")
    print(f"✓ 단어 수정 성공")

def test_06_toggle_favorite(self):
    """즐겨찾기 토글 테스트"""
    print("\n[TEST 14] 즐겨찾기 토글")
    
    word_id = self.word_service.add_word(
        category_id=self.category_id,
        english_word="favorite",
        korean_meaning="즐겨찾기"
    )
    
    # 즐겨찾기 ON
    self.word_service.toggle_favorite(word_id)
    word = self.word_service.get_word_by_id(word_id)
    self.assertTrue(word.is_favorite)
    print(f"✓ 즐겨찾기 ON")
    
    # 즐겨찾기 OFF
    self.word_service.toggle_favorite(word_id)
    word = self.word_service.get_word_by_id(word_id)
    self.assertFalse(word.is_favorite)
    print(f"✓ 즐겨찾기 OFF")

def test_07_get_words_by_difficulty(self):
    """난이도별 조회 테스트"""
    print("\n[TEST 15] 난이도별 조회")
    
    self.word_service.add_word(self.category_id, "easy", "쉬운", difficulty_level="쉬움")
    self.word_service.add_word(self.category_id, "normal", "보통", difficulty_level="보통")
    self.word_service.add_word(self.category_id, "hard", "어려운", difficulty_level="어려움")
    
    easy_words = self.word_service.get_words_by_difficulty("쉬움")
    self.assertEqual(len(easy_words), 1)
    print(f"✓ '쉬움' 난이도: {len(easy_words)}개")

def run_tests():
    """테스트 실행 함수"""
    print("=" * 60)
    print("Service 계층 통합 테스트 시작")
    print("=" * 60)
    
    # 테스트 스위트 생성
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestValidator))
    suite.addTests(loader.loadTestsFromTestCase(TestCategoryService))
    suite.addTests(loader.loadTestsFromTestCase(TestWordService))
    
    # 테스트 실행
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "=" * 60)
    print("테스트 결과 요약")
    print("=" * 60)
    print(f"총 테스트: {result.testsRun}개")
    print(f"성공: {result.testsRun - len(result.failures) - len(result.errors)}개")
    print(f"실패: {len(result.failures)}개")
    print(f"오류: {len(result.errors)}개")
    print("=" * 60)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)