import unittest
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db_manager import DatabaseManager
from dao.word_dao import WordDAO
from dao.category_dao import CategoryDAO
from models.word import Word
from models.category import Category
from utils.exceptions import DuplicateWordError, WordNotFoundError, ValidationError
class TestWordDAO(unittest.TestCase):
    """Word DAO 통합 테스트"""

@classmethod
def setUpClass(cls):
    """테스트 시작 전 실행 (클래스 단위)"""
    cls.test_db_path = 'test_vocab.db'
    cls.db_manager = DatabaseManager(cls.test_db_path)
    cls.db_manager.initialize_database()
    print(f"\n테스트 DB 생성: {cls.test_db_path}")

@classmethod
def tearDownClass(cls):
    """테스트 종료 후 실행 (클래스 단위)"""
    cls.db_manager.close()
    if os.path.exists(cls.test_db_path):
        os.remove(cls.test_db_path)
        print(f"테스트 DB 삭제: {cls.test_db_path}")

def setUp(self):
    """각 테스트 메서드 실행 전"""
    self.conn = self.db_manager.get_connection()
    self.word_dao = WordDAO(self.conn)
    self.category_dao = CategoryDAO(self.conn)
    
    # 테스트용 카테고리 생성
    self.test_category = Category(
        category_name='테스트카테고리',
        description='테스트용'
    )
    self.category_id = self.category_dao.add_category(self.test_category)

def tearDown(self):
    """각 테스트 메서드 실행 후"""
    # 테스트 데이터 정리
    self.conn.execute("DELETE FROM words")
    self.conn.execute("DELETE FROM word_categories WHERE category_name != '미분류'")
    self.conn.commit()

def test_01_add_word(self):
    """단어 추가 테스트"""
    print("\n[TEST 1] 단어 추가 테스트")
    
    word = Word(
        category_id=self.category_id,
        english_word='apple',
        korean_meaning='사과',
        part_of_speech='명사',
        example_sentence='I like apples.',
        difficulty_level='쉬움'
    )
    
    word_id = self.word_dao.add_word(word)
    
    self.assertIsNotNone(word_id)
    self.assertGreater(word_id, 0)
    print(f"✓ 단어 추가 성공: ID={word_id}")

def test_02_get_word_by_id(self):
    """단어 ID로 조회 테스트"""
    print("\n[TEST 2] 단어 조회 테스트")
    
    # 단어 추가
    word = Word(
        category_id=self.category_id,
        english_word='banana',
        korean_meaning='바나나'
    )
    word_id = self.word_dao.add_word(word)
    
    # 조회
    retrieved_word = self.word_dao.get_word_by_id(word_id)
    
    self.assertIsNotNone(retrieved_word)
    self.assertEqual(retrieved_word.english_word, 'banana')
    self.assertEqual(retrieved_word.korean_meaning, '바나나')
    print(f"✓ 단어 조회 성공: {retrieved_word}")

def test_03_update_word(self):
    """단어 수정 테스트"""
    print("\n[TEST 3] 단어 수정 테스트")
    
    # 단어 추가
    word = Word(
        category_id=self.category_id,
        english_word='grape',
        korean_meaning='포도'
    )
    word_id = self.word_dao.add_word(word)
    
    # 수정
    word.word_id = word_id
    word.korean_meaning = '포도(수정됨)'
    word.memo = '수정 테스트'
    
    result = self.word_dao.update_word(word)
    
    self.assertTrue(result)
    
    # 수정 확인
    updated_word = self.word_dao.get_word_by_id(word_id)
    self.assertEqual(updated_word.korean_meaning, '포도(수정됨)')
    self.assertEqual(updated_word.memo, '수정 테스트')
    print(f"✓ 단어 수정 성공: {updated_word}")

def test_04_delete_word(self):
    """단어 삭제 테스트"""
    print("\n[TEST 4] 단어 삭제 테스트")
    
    # 단어 추가
    word = Word(
        category_id=self.category_id,
        english_word='orange',
        korean_meaning='오렌지'
    )
    word_id = self.word_dao.add_word(word)
    
    # 삭제
    result = self.word_dao.delete_word(word_id)
    self.assertTrue(result)
    
    # 삭제 확인
    deleted_word = self.word_dao.get_word_by_id(word_id)
    self.assertIsNone(deleted_word)
    print(f"✓ 단어 삭제 성공: ID={word_id}")

def test_05_search_words(self):
    """단어 검색 테스트"""
    print("\n[TEST 5] 단어 검색 테스트")
    
    # 테스트 단어 3개 추가
    words = [
        Word(category_id=self.category_id, english_word='apple', korean_meaning='사과'),
        Word(category_id=self.category_id, english_word='application', korean_meaning='응용프로그램'),
        Word(category_id=self.category_id, english_word='banana', korean_meaning='바나나')
    ]
    
    for word in words:
        self.word_dao.add_word(word)
    
    # 영어 단어 검색 (부분 일치)
    results = self.word_dao.search_words('app')
    self.assertEqual(len(results), 2)
    print(f"✓ 'app' 검색 결과: {len(results)}개")
    
    # 한글 뜻 검색
    results = self.word_dao.search_words('사과')
    self.assertEqual(len(results), 1)
    self.assertEqual(results[0].english_word, 'apple')
    print(f"✓ '사과' 검색 결과: {results[0].english_word}")

def test_06_duplicate_word(self):
    """중복 단어 추가 테스트"""
    print("\n[TEST 6] 중복 단어 방지 테스트")
    
    word1 = Word(
        category_id=self.category_id,
        english_word='duplicate',
        korean_meaning='중복'
    )
    self.word_dao.add_word(word1)
    
    # 같은 카테고리에 같은 단어 추가 시도
    word2 = Word(
        category_id=self.category_id,
        english_word='duplicate',
        korean_meaning='중복2'
    )
    
    with self.assertRaises(DuplicateWordError):
        self.word_dao.add_word(word2)
    
    print("✓ 중복 단어 방지 성공")

def test_07_favorite_toggle(self):
    """즐겨찾기 토글 테스트"""
    print("\n[TEST 7] 즐겨찾기 토글 테스트")
    
    word = Word(
        category_id=self.category_id,
        english_word='favorite',
        korean_meaning='즐겨찾기',
        is_favorite=False
    )
    word_id = self.word_dao.add_word(word)
    
    # 즐겨찾기 ON
    self.word_dao.toggle_favorite(word_id)
    word_after_toggle = self.word_dao.get_word_by_id(word_id)
    self.assertTrue(word_after_toggle.is_favorite)
    print(f"✓ 즐겨찾기 ON: {word_after_toggle.is_favorite}")
    
    # 즐겨찾기 OFF
    self.word_dao.toggle_favorite(word_id)
    word_after_toggle2 = self.word_dao.get_word_by_id(word_id)
    self.assertFalse(word_after_toggle2.is_favorite)
    print(f"✓ 즐겨찾기 OFF: {word_after_toggle2.is_favorite}")

def test_08_get_words_by_category(self):
    """카테고리별 단어 조회 테스트"""
    print("\n[TEST 8] 카테고리별 조회 테스트")
    
    # 첫 번째 카테고리에 단어 2개 추가
    for i in range(2):
        word = Word(
            category_id=self.category_id,
            english_word=f'word{i}',
            korean_meaning=f'단어{i}'
        )
        self.word_dao.add_word(word)
    
    # 두 번째 카테고리 생성 및 단어 1개 추가
    category2 = Category(category_name='카테고리2')
    category2_id = self.category_dao.add_category(category2)
    word3 = Word(
        category_id=category2_id,
        english_word='word3',
        korean_meaning='단어3'
    )
    self.word_dao.add_word(word3)
    
    # 첫 번째 카테고리 단어 조회
    words_cat1 = self.word_dao.get_words_by_category(self.category_id)
    self.assertEqual(len(words_cat1), 2)
    print(f"✓ 카테고리1 단어 수: {len(words_cat1)}개")
    
    # 두 번째 카테고리 단어 조회
    words_cat2 = self.word_dao.get_words_by_category(category2_id)
    self.assertEqual(len(words_cat2), 1)
    print(f"✓ 카테고리2 단어 수: {len(words_cat2)}개")

def test_09_word_validation(self):
    """단어 데이터 검증 테스트"""
    print("\n[TEST 9] 단어 검증 테스트")
    
    # 영어 단어 없음
    word1 = Word(
        category_id=self.category_id,
        english_word='',
        korean_meaning='테스트'
    )
    valid, msg = word1.validate()
    self.assertFalse(valid)
    print(f"✓ 검증 실패: {msg}")
    
    # 한글 뜻 없음
    word2 = Word(
        category_id=self.category_id,
        english_word='test',
        korean_meaning=''
    )
    valid, msg = word2.validate()
    self.assertFalse(valid)
    print(f"✓ 검증 실패: {msg}")
    
    # 정상 단어
    word3 = Word(
        category_id=self.category_id,
        english_word='valid',
        korean_meaning='유효한'
    )
    valid, msg = word3.validate()
    self.assertTrue(valid)
    print(f"✓ 검증 성공")

def test_10_category_operations(self):
    """카테고리 작업 테스트"""
    print("\n[TEST 10] 카테고리 작업 테스트")
    
    # 전체 카테고리 조회
    all_categories = self.category_dao.get_all_categories()
    self.assertGreater(len(all_categories), 0)
    print(f"✓ 전체 카테고리 수: {len(all_categories)}개")
    
    # 카테고리 이름으로 조회
    test_cat = self.category_dao.get_category_by_name('테스트카테고리')
    self.assertIsNotNone(test_cat)
    self.assertEqual(test_cat.category_id, self.category_id)
    print(f"✓ 카테고리 조회: {test_cat}")
    
    # 카테고리의 단어 수 조회
    word = Word(
        category_id=self.category_id,
        english_word='test',
        korean_meaning='테스트'
    )
    self.word_dao.add_word(word)
    
    word_count = self.category_dao.get_category_word_count(self.category_id)
    self.assertEqual(word_count, 1)
    print(f"✓ 카테고리 단어 수: {word_count}개")

def run_tests():
    """테스트 실행 함수"""
    print("=" * 60)
    print("Word DAO 통합 테스트 시작")
    print("=" * 60)
    
    # 테스트 스위트 생성
    suite = unittest.TestLoader().loadTestsFromTestCase(TestWordDAO)
    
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