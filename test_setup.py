# 2025-10-27 - Smart Vocab - 기본 설정 테스트
# 📂 파일 위치: smart_vocab/test_setup.py
# 목적: DB 연결 및 로깅 테스트

import sys
import traceback

try:
    from utils.logger import initialize_logging, get_logger
    from database.db_manager import get_db_manager

    def test_basic_setup():
        """기본 설정 테스트"""
        
        # 1. 로깅 초기화
        print("1. 로깅 시스템 초기화...")
        initialize_logging()
        logger = get_logger(__name__)
        logger.info("로깅 시스템 정상 작동")
        
        # 2. 데이터베이스 연결
        print("2. 데이터베이스 연결...")
        db = get_db_manager()
        logger.info("데이터베이스 연결 성공")
        
        # 3. 데이터베이스 초기화
        print("3. 데이터베이스 초기화 (테이블 생성)...")
        db.initialize_database()
        logger.info("데이터베이스 초기화 완료")
        
        # 4. 기본 데이터 확인
        print("4. 기본 데이터 확인...")
        cursor = db.execute_query("SELECT * FROM word_categories")
        categories = cursor.fetchall()
        logger.info(f"카테고리 개수: {len(categories)}")
        for cat in categories:
            logger.info(f"  - {cat['category_name']}: {cat['description']}")
        
        cursor = db.execute_query("SELECT * FROM user_settings")
        settings = cursor.fetchall()
        logger.info(f"설정 개수: {len(settings)}")
        for setting in settings:
            logger.info(f"  - {setting['setting_key']}: {setting['setting_value']}")
        
        print("\n✅ 모든 기본 설정 테스트 완료!")
        print(f"📁 로그 파일 위치: logs/app.log")
        print(f"📁 데이터베이스 위치: database/vocab.db")

    if __name__ == "__main__":
        test_basic_setup()
        input("\n계속하려면 Enter를 누르세요...")

except Exception as e:
    print("\n❌ 오류 발생!")
    print(f"오류 메시지: {e}")
    print("\n상세 오류:")
    traceback.print_exc()
    input("\n계속하려면 Enter를 누르세요...")