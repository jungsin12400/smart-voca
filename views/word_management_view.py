# 2025-10-27 - Smart Vocab - 단어 관리 뷰
# 파일 위치: views/word_management_view.py - v1
# 목적: 단어 목록/검색/필터/버튼 UI와 시그널 제공 (데이터 바인딩은 컨트롤러)

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QSizePolicy, QSpacerItem
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import logging

logger = logging.getLogger(__name__)

COLUMNS = [
    "영어단어", "한글뜻", "품사", "난이도", "메모", "최종학습일", "오답률"
]

class WordManagementView(QWidget):
    """단어 관리 탭 View: UI와 사용자 입력 시그널만 제공"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        logger.info("WordManagementView 초기화 완료")

    # -------------------------
    # Public helpers (Controller에서 호출)
    # -------------------------
    def set_categories(self, categories):
        """카테고리 콤보 갱신 (선두에 '전체' 유지)"""
        if categories is None:
            categories = []
        current = self.category_combo.currentText() if self.category_combo.count() else "전체"
        self.category_combo.blockSignals(True)
        self.category_combo.clear()
        self.category_combo.addItem("전체")
        for c in categories:
            if c and c != "전체":
                self.category_combo.addItem(str(c))
        # 기존 선택 복원(없으면 '전체')
        idx = self.category_combo.findText(current)
        self.category_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.category_combo.blockSignals(False)

    def clear_table(self):
        """테이블 초기화"""
        self.table.setRowCount(0)
        self.update_count_label(0)

    def set_rows(self, rows):
        """
        rows: list[dict] with keys:
          english_word, korean_meaning, part_of_speech, level, note, last_study_date, wrong_rate
        """
        rows = rows or []
        self.table.setRowCount(len(rows))
        for r, data in enumerate(rows):
            values = [
                data.get("english_word", ""),
                data.get("korean_meaning", ""),
                data.get("part_of_speech", ""),
                data.get("level", ""),
                data.get("note", ""),
                data.get("last_study_date", ""),
                str(data.get("wrong_rate", "")),
            ]
            for c, val in enumerate(values):
                item = QTableWidgetItem(str(val))
                # 가운데/우측 정렬 적절히 조정 (오답률/날짜는 가운데)
                if COLUMNS[c] in ("오답률", "최종학습일"):
                    item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(r, c, item)
        self.update_count_label(len(rows))

    def selected_row_indices(self):
        """선택된 행 인덱스 목록 반환"""
        sel = self.table.selectionModel().selectedRows()
        return [idx.row() for idx in sel] if sel else []

    def current_category(self):
        """현재 선택 카테고리 문자열"""
        return self.category_combo.currentText()

    def search_text(self):
        """검색어 반환"""
        return self.search_edit.text().strip()

    def update_count_label(self, count: int):
        """총 건수 라벨 업데이트"""
        self.count_label.setText(f"총 {count}건")

    # -------------------------
    # UI
    # -------------------------
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        # 상단: 카테고리 + 검색
        top_bar = QHBoxLayout()
        top_bar.setSpacing(8)

        lbl_cat = QLabel("카테고리:")
        self.category_combo = QComboBox()
        self.category_combo.setSizeAdjustPolicy(QComboBox.AdjustToContents)

        lbl_search = QLabel("검색:")
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("영어/한글 검색")
        self.search_btn = QPushButton("🔍")
        self.search_btn.setToolTip("검색 (Enter)")

        # 가독성 폰트(미설치 환경 예외 무시)
        try:
            for w in (lbl_cat, lbl_search):
                w.setFont(QFont("맑은 고딕", 10))
        except Exception:
            pass

        top_bar.addWidget(lbl_cat)
        top_bar.addWidget(self.category_combo, 1)
        top_bar.addSpacing(12)
        top_bar.addWidget(lbl_search)
        top_bar.addWidget(self.search_edit, 2)
        top_bar.addWidget(self.search_btn)

        # 두번째 줄: 동작 버튼들
        btn_bar = QHBoxLayout()
        btn_bar.setSpacing(8)

        self.add_btn = QPushButton("+ 단어추가")
        self.upload_btn = QPushButton("📁 업로드")
        self.download_btn = QPushButton("💾 다운로드")
        self.delete_btn = QPushButton("🗑️ 삭제")

        btn_bar.addWidget(self.add_btn)
        btn_bar.addWidget(self.upload_btn)
        btn_bar.addWidget(self.download_btn)
        btn_bar.addWidget(self.delete_btn)
        btn_bar.addItem(QSpacerItem(20, 10, QSizePolicy.Expanding, QSizePolicy.Minimum))

        # 테이블
        self.table = QTableWidget(0, len(COLUMNS))
        self.table.setHorizontalHeaderLabels(COLUMNS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        # 하단 상태 라벨
        bottom_bar = QHBoxLayout()
        bottom_bar.setSpacing(8)
        self.count_label = QLabel("총 0건")
        bottom_bar.addWidget(self.count_label)
        bottom_bar.addItem(QSpacerItem(20, 10, QSizePolicy.Expanding, QSizePolicy.Minimum))

        # 루트에 배치
        root.addLayout(top_bar)
        root.addLayout(btn_bar)
        root.addWidget(self.table)
        root.addLayout(bottom_bar)

        # 초기 값
        self.set_categories([])
        self.clear_table()

        # 기본 시그널 연결(컨트롤러에서도 재바인딩 가능)
        self._wire_default_signals()

    def _wire_default_signals(self):
        """뷰 단에서 가능한 기본 시그널 연결(필요시 컨트롤러에서 재연결)"""
        # 검색 트리거
        self.search_btn.clicked.connect(self._emit_search_log)
        self.search_edit.returnPressed.connect(self._emit_search_log)
        self.category_combo.currentIndexChanged.connect(self._emit_search_log)
        # 더블클릭 로그 (5단계에서 수정 다이얼로그 연결 예정)
        self.table.cellDoubleClicked.connect(lambda r, c: logger.debug(f"cellDoubleClicked: row={r}, col={c}"))

    # 내부: 지금은 로그만 남김 (컨트롤러에서 실제 슬롯 연결 예정)
    def _emit_search_log(self):
        logger.debug(f"검색 트리거: category='{self.current_category()}', text='{self.search_text()}'")
