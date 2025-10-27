# 2025-10-27 - Smart Vocab - 단어 관리 컨트롤러
# 파일 위치: controllers/word_controller.py - v1
# 목적: WordManagementView와 Service 계층 연결, 이벤트 처리, 상태바 갱신

from PyQt5.QtCore import QObject, pyqtSlot
import logging
from typing import Any, List, Dict, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from views.word_management_view import WordManagementView
    from views.main_window import MainWindow

logger = logging.getLogger(__name__)

class WordController(QObject):
    """
    단어 관리 컨트롤러
    - View의 사용자 이벤트를 수신
    - Service 호출로 데이터 조회/가공
    - View/상태바 업데이트
    """

    def __init__(
        self,
        view: "WordManagementView",
        main_window: "MainWindow",
        word_service: Optional[Any] = None,
        category_service: Optional[Any] = None,
        parent: Optional[QObject] = None,
    ) -> None:
        super().__init__(parent)
        self.view = view
        self.main_window = main_window
        self.word_service = word_service
        self.category_service = category_service

        self._bind_signals()
        self._initial_load()

    # ---------------------------
    # Setup
    # ---------------------------
    def _bind_signals(self) -> None:
        v = self.view
        v.search_btn.clicked.connect(self._on_search)
        v.search_edit.returnPressed.connect(self._on_search)
        v.category_combo.currentIndexChanged.connect(self._on_category_changed)

        v.add_btn.clicked.connect(self._on_add_clicked)
        v.delete_btn.clicked.connect(self._on_delete_clicked)
        v.upload_btn.clicked.connect(self._on_upload_clicked)
        v.download_btn.clicked.connect(self._on_download_clicked)

        v.table.cellDoubleClicked.connect(self._on_cell_double_clicked)

    def _initial_load(self) -> None:
        """초기 카테고리/목록 로드 (서비스 없을 땐 목데이터/빈데이터)"""
        # 카테고리
        categories = self._safe_get_categories()
        self.view.set_categories(categories)
        # 초기 조회
        self._refresh_table(query_text="", category="전체")
        self._status("단어 관리 탭 준비 완료")

    # ---------------------------
    # Slots (UI Handlers)
    # ---------------------------
    @pyqtSlot()
    def _on_search(self) -> None:
        query = self.view.search_text()
        cat = self.view.current_category()
        logger.debug(f"검색 실행: cat='{cat}', query='{query}'")
        self._refresh_table(query_text=query, category=cat)
        self._status(f"검색 완료: '{query or '전체'}' / {cat}")

    @pyqtSlot(int)
    def _on_category_changed(self, _index: int) -> None:
        cat = self.view.current_category()
        query = self.view.search_text()
        logger.debug(f"카테고리 변경: cat='{cat}', query='{query}'")
        self._refresh_table(query_text=query, category=cat)
        self._status(f"카테고리 '{cat}' 적용")

    @pyqtSlot()
    def _on_add_clicked(self) -> None:
        # 5단계에서 다이얼로그 연결 예정
        self._status("단어 추가(준비 중)")

    @pyqtSlot()
    def _on_delete_clicked(self) -> None:
        # 5단계에서 실제 삭제 구현 예정
        rows = self.view.selected_row_indices()
        if rows:
            self._status(f"{len(rows)}개 항목 삭제(준비 중)")
        else:
            self._status("삭제할 항목을 선택하세요")

    @pyqtSlot()
    def _on_upload_clicked(self) -> None:
        # 5단계 파일 서비스 연계 예정
        self._status("업로드(준비 중)")

    @pyqtSlot()
    def _on_download_clicked(self) -> None:
        # 5단계 파일 서비스 연계 예정
        self._status("다운로드(준비 중)")

    @pyqtSlot(int, int)
    def _on_cell_double_clicked(self, row: int, col: int) -> None:
        # 5단계 수정 다이얼로그 예정
        self._status(f"행 {row+1} 더블클릭 (수정 준비 중)")

    # ---------------------------
    # Core
    # ---------------------------
    def _refresh_table(self, query_text: str, category: str) -> None:
        """서비스를 통해 테이블 데이터 조회 후 View 갱신"""
        try:
            rows: List[Dict] = []
            if self.word_service:
                # 서비스 시그니처 가정:
                # - search_words(query: str, category: Optional[str]) -> List[Dict]
                # - get_words_by_category(category: str) -> List[Dict]
                if query_text:
                    rows = self.word_service.search_words_for_ui(query_text=query_text,category_name=(category if category != "전체" else None),)
                else:
                    if category == "전체":
                        rows = self.word_service.search_words_for_ui(query_text="", category_name=None)
                    else:
                         rows = self.word_service.get_words_by_category_name(category)
                         
                rows = self._mock_rows(query_text, category)

            self.view.set_rows(rows)
            logger.info(f"목록 갱신: {len(rows)}건")
        except Exception as e:
            logger.exception("목록 갱신 중 오류")
            self.view.clear_table()
            self._status("오류: 목록을 불러오지 못했습니다.")

    def _safe_get_categories(self) -> List[str]:
        """서비스가 없거나 실패해도 안전하게 기본 카테고리 제공"""
        try:
            if self.category_service:
                # 서비스 시그니처 가정: get_all() -> List[str] 또는 List[Dict{name: str}]
                cats = self.category_service.get_all()
                if cats and isinstance(cats[0], dict):
                    cats = [c.get("name", "") for c in cats]
                # 빈 문자열/None 제거
                cats = [c for c in (cats or []) if c]
                return cats
        except Exception:
            logger.exception("카테고리 로드 중 오류")
        # 기본값
        return ["교과서", "토익", "자작"]

    # ---------------------------
    # Utils
    # ---------------------------
    def _status(self, message: str) -> None:
        try:
            self.main_window.update_status(message)
        except Exception:
            logger.debug(f"[STATUS] {message}")

    def _mock_rows(self, query_text: str, category: str) -> List[Dict]:
        """서비스 미구현 시 간단한 목 데이터로 화면 테스트"""
        base = [
            dict(english_word="apple", korean_meaning="사과", part_of_speech="n", level="쉬움",
                 note="", last_study_date="2025-10-13", wrong_rate="5%"),
            dict(english_word="banana", korean_meaning="바나나", part_of_speech="n", level="쉬움",
                 note="중요", last_study_date="2025-10-12", wrong_rate="0%"),
            dict(english_word="abstract", korean_meaning="추상적인", part_of_speech="adj", level="어려움",
                 note="", last_study_date="2025-10-11", wrong_rate="67%"),
        ]
        rows = base
        if category != "전체":
            # 간단한 필터(데모)
            rows = [r for r in rows if category in ("교과서", "토익", "자작")]
        if query_text:
            q = query_text.lower()
            rows = [r for r in rows if q in r["english_word"].lower() or q in r["korean_meaning"].lower()]
        return rows
