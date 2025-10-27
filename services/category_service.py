# 2025-10-27 - Smart Vocab - 카테고리 서비스
# 파일 위치: services/category_service.py - v2
# 목적: 카테고리 CRUD와 기본 카테고리 보호, 일관된 예외 처리

from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

# 프로젝트 공용 예외가 있다면 import 하세요.
class ValidationError(Exception): ...
class CategoryNotFoundError(Exception): ...

class CategoryService:
    """카테고리 비즈니스 로직"""
    def __init__(self, category_dao):
        """
        Args:
            category_dao: dao.category_dao.CategoryDAO
        """
        self.category_dao = category_dao

    # ---------- 조회 ----------
    def get_all(self) -> List[Dict]:
        """전체 카테고리 목록 반환 (dict: category_id, name, ...)."""
        cats = self.category_dao.get_all()
        return cats or []

    def get_default_category_id(self) -> int:
        """기본 카테고리(예: '미분류')의 ID를 반환. 없다면 생성."""
        cid = self.category_dao.get_default_category_id()
        if cid is not None:
            return cid
        # 기본 카테고리 자동 생성 로직이 DAO에 있다면 사용
        cid = self.category_dao.ensure_default()
        if cid is None:
            raise ValidationError("기본 카테고리를 생성하지 못했습니다.")
        return cid

    def find_by_name(self, name: str) -> Optional[Dict]:
        """이름으로 카테고리 조회."""
        if not name or not name.strip():
            return None
        return self.category_dao.find_by_name(name.strip())

    # ---------- 생성/수정/삭제 ----------
    def add_category(self, name: str) -> int:
        """카테고리 추가 (중복 방지)."""
        name = (name or "").strip()
        if not name:
            raise ValidationError("카테고리 이름은 필수입니다.")
        if self.category_dao.find_by_name(name):
            raise ValidationError("이미 존재하는 카테고리입니다.")
        cid = self.category_dao.insert({"name": name})
        logger.info(f"카테고리 추가: id={cid}, name='{name}'")
        return cid

    def update_category(self, category_id: int, name: str) -> None:
        """카테고리명 변경 (중복/빈값 방지)."""
        if not category_id:
            raise ValidationError("category_id는 필수입니다.")
        name = (name or "").strip()
        if not name:
            raise ValidationError("카테고리 이름은 필수입니다.")
        exists = self.category_dao.find_by_name(name)
        if exists and exists.get("category_id") != category_id:
            raise ValidationError("다른 카테고리와 이름이 중복됩니다.")
        success = self.category_dao.update(category_id, {"name": name})
        if not success:
            raise CategoryNotFoundError(f"카테고리를 찾을 수 없습니다: id={category_id}")
        logger.info(f"카테고리 수정: id={category_id} -> '{name}'")

    def delete_category(self, category_id: int) -> None:
        """카테고리 삭제 (기본 카테고리 보호)."""
        if not category_id:
            raise ValidationError("category_id는 필수입니다.")
        if category_id == self.get_default_category_id():
            raise ValidationError("기본 카테고리는 삭제할 수 없습니다.")
        success = self.category_dao.delete(category_id)
        if not success:
            raise CategoryNotFoundError(f"카테고리를 찾을 수 없습니다: id={category_id}")
        logger.info(f"카테고리 삭제: id={category_id}")

    # ---------- 집계 ----------
    def get_categories_with_word_count(self) -> List[Dict]:
        """
        카테고리별 단어 수 집계 (N+1 방지: DAO에서 집계 쿼리로 한 번에 가져오기 권장).
        반환 예: [{"category_id":1,"name":"교과서","word_count":120}, ...]
        """
        rows = self.category_dao.fetch_with_word_count()  # 없으면 DAO에 추가해주세요.
        return rows or []
