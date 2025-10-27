# 2025-10-27 - Smart Vocab - 단어 서비스
# 파일 위치: services/word_service.py - v2
# 목적: 단어 CRUD/검색 비즈니스 로직, UI 표준 포맷 변환, 예외/중복 검증

from typing import Optional, Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class ValidationError(Exception): ...
class WordNotFoundError(Exception): ...

class WordService:
    """단어 비즈니스 로직 (검증/중복 방지/DAO 연계/뷰 변환)"""

    def __init__(self, word_dao, category_dao, validator):
        """
        Args:
            word_dao: dao.word_dao.WordDAO
            category_dao: dao.category_dao.CategoryDAO
            validator: utils.validator (normalize_word_payload, validate_word_payload)
        """
        self.word_dao = word_dao
        self.category_dao = category_dao
        self.validator = validator

    # ---------- 조회 ----------
    def search_words_for_ui(self, query_text: str = "", category_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        UI/컨트롤러 호환 검색:
        - query_text가 비면 전체 또는 카테고리 전체
        - category_name이 '전체'/None이면 전체
        - 반환은 UI 표준 포맷(dict) 리스트
        """
        q = (query_text or "").strip()
        cid = self._resolve_category_id(category_name)
        if q:
            rows = self.word_dao.search(query_text=q, category_id=cid)
        else:
            rows = self.word_dao.find_by_category(category_id=cid) if cid else self.word_dao.find_all()
        return [self._to_view_row(r) for r in (rows or [])]

    def get_words_by_category_name(self, category_name: str) -> List[Dict[str, Any]]:
        cid = self._require_category_id(category_name)
        rows = self.word_dao.find_by_category(category_id=cid)
        return [self._to_view_row(r) for r in (rows or [])]

    # ---------- 생성/수정/삭제 ----------
    def add_word(self, payload: Dict[str, Any]) -> int:
        data = self.validator.normalize_word_payload(payload)
        self.validator.validate_word_payload(data)

        cat_id = self._require_category_id(data["category_name"])
        eng = data["english_word"].strip()
        if self.word_dao.exists_in_category(english_word=eng, category_id=cat_id):
            raise ValidationError("이미 해당 카테고리에 존재하는 단어입니다.")

        word_id = self.word_dao.insert({
            "category_id": cat_id,
            "english_word": eng,
            "korean_meaning": data["korean_meaning"].strip(),
            "part_of_speech": data.get("part_of_speech", "").strip(),
            "difficulty_level": data.get("difficulty_level"),
            "memo": data.get("memo", "").strip(),
        })
        logger.info(f"단어 추가: id={word_id}, '{eng}'")
        return word_id

    def update_word(self, word_id: int, payload: Dict[str, Any]) -> None:
        if not word_id:
            raise ValidationError("word_id는 필수입니다.")
        data = self.validator.normalize_word_payload(payload)
        self.validator.validate_word_payload(data)

        cat_id = self._require_category_id(data["category_name"])
        eng = data["english_word"].strip()

        if self.word_dao.exists_in_category(english_word=eng, category_id=cat_id, exclude_word_id=word_id):
            raise ValidationError("이미 해당 카테고리에 존재하는 단어입니다.")

        success = self.word_dao.update(word_id, {
            "category_id": cat_id,
            "english_word": eng,
            "korean_meaning": data["korean_meaning"].strip(),
            "part_of_speech": data.get("part_of_speech", "").strip(),
            "difficulty_level": data.get("difficulty_level"),
            "memo": data.get("memo", "").strip(),
        })
        if not success:
            raise WordNotFoundError(f"단어를 찾을 수 없습니다: id={word_id}")
        logger.info(f"단어 수정: id={word_id}, '{eng}'")

    def delete_words(self, word_ids: List[int]) -> int:
        ids = [i for i in (word_ids or []) if isinstance(i, int)]
        if not ids:
            return 0
        deleted = self.word_dao.delete_many(ids)
        if deleted != len(ids):
            logger.warning(f"삭제 요청 {len(ids)}건 중 {deleted}건만 삭제됨")
        return deleted

    # ---------- 내부 유틸 ----------
    def _resolve_category_id(self, category_name: Optional[str]) -> Optional[int]:
        if not category_name or category_name == "전체":
            return None
        c = self.category_dao.find_by_name(category_name)
        return c["category_id"] if c else None

    def _require_category_id(self, category_name: str) -> int:
        cid = self._resolve_category_id(category_name)
        if cid is None:
            raise ValidationError(f"존재하지 않는 카테고리: {category_name}")
        return cid

    def _to_view_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """
        DAO row -> UI 표준 포맷 매핑
        기대 입력 키 예시:
          word_id, english_word, korean_meaning, part_of_speech, difficulty_level, memo,
          updated_at(YYYY-MM-DD HH:MM:SS), wrong_rate(float 0~1), category_name
        """
        last = row.get("updated_at") or ""
        last = last[:10] if isinstance(last, str) else ""
        wr = row.get("wrong_rate")
        if isinstance(wr, float):
            wr = f"{int(round(wr * 100))}%"
        else:
            wr = ""
        return {
            "word_id": row.get("word_id"),
            "english_word": row.get("english_word", ""),
            "korean_meaning": row.get("korean_meaning", ""),
            "part_of_speech": row.get("part_of_speech", ""),
            "level": row.get("difficulty_level", ""),
            "note": row.get("memo", ""),
            "last_study_date": last,
            "wrong_rate": wr,
            "category_name": row.get("category_name", ""),
        }

# 2025-10-27 - Smart Vocab - 단어 서비스
# 파일 위치: services/word_service.py - v2 (추가: find_for_learning)

import random
from typing import Optional, List, Dict, Any

class WordService:
    # ... (생략: 기존 코드 그대로 유지)

    # ---------- 학습 전용 조회 ----------
    def find_for_learning(self, category_name: Optional[str], limit: int) -> List[Dict[str, Any]]:
        """
        학습용 단어 N개 반환 (랜덤 샘플링)
        - category_name 가 None/'전체' 면 전체에서 추출
        - DAO에 전용 API가 없어도 동작하도록 fallback 구성
        - 반환은 UI 표준 포맷(dict) 리스트
        """
        limit = max(1, int(limit or 10))
        try:
            cid = self._resolve_category_id(category_name)  # None이면 전체
            # 1) 가능한 한 가벼운 경로: 카테고리 단건 조회 → 샘플
            if cid:
                rows = self.word_dao.find_by_category(category_id=cid) or []
            else:
                # DAO에 find_all()이 있다면 사용, 없으면 search("") 대체
                rows = []
                if hasattr(self.word_dao, "find_all"):
                    rows = self.word_dao.find_all() or []
                else:
                    rows = self.word_dao.search(query_text="", category_id=None) or []

            # 샘플링
            if len(rows) > limit:
                rows = random.sample(rows, limit)

            # UI 표준 포맷으로 변환
            return [self._to_view_row(r) for r in rows]
        except Exception:
            # 실패 시 빈 리스트 (컨트롤러가 세션 비활성 처리)
            import logging
            logging.getLogger(__name__).exception("find_for_learning 호출 실패")
            return []
