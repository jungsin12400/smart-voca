# 2025-10-27 - Smart Vocab - 암기 학습 뷰
# 파일 위치: views/learning_view.py - v1
# 목적: 학습 세션 UI와 사용자 입력 시그널 제공(비즈니스 로직/데이터는 컨트롤러/서비스에서 처리)

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QSpacerItem, QSizePolicy, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
import logging

logger = logging.getLogger(__name__)

SESSION_SIZES_DEFAULT = [10, 20, 30]

class LearningView(QWidget):
    """
    암기 학습 탭 View
    - 세션 조건(카테고리/세션 크기) 입력
    - 카드 앞/뒷면 표시
    - 진행/정답률 표시
    - 버튼 시그널만 제공(로직은 컨트롤러에서 처리)
    """

    # Controller 연결용 시그널
    startClicked = pyqtSignal(str, int)      # (category_name, size)
    revealClicked = pyqtSignal()
    correctClicked = pyqtSignal()
    wrongClicked = pyqtSignal()
    prevClicked = pyqtSignal()
    nextClicked = pyqtSignal()
    ttsClicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._front_shown = True
        self._build_ui()
        self._wire_events()
        logger.info("LearningView 초기화 완료")

    # -----------------------
    # Public API (Controller에서 호출)
    # -----------------------
    def set_categories(self, categories):
        """카테고리 콤보박스 갱신. 선두 '전체' 고정."""
        categories = categories or []
        self.category_combo.blockSignals(True)
        self.category_combo.clear()
        self.category_combo.addItem("전체")
        for c in categories:
            if c and c != "전체":
                self.category_combo.addItem(str(c))
        self.category_combo.blockSignals(False)

    def set_session_sizes(self, sizes=None):
        """세션 크기 콤보박스 갱신."""
        sizes = sizes or SESSION_SIZES_DEFAULT
        self.size_combo.blockSignals(True)
        self.size_combo.clear()
        for n in sizes:
            self.size_combo.addItem(str(n))
        self.size_combo.blockSignals(False)

    def set_card_front(self, english_word: str):
        """카드 앞면(영어) 설정 및 표시."""
        self.front_label.setText(english_word or "")
        if not self._front_shown:
            self._toggle_card(show_front=True)

    def set_card_back(self, korean_meaning: str, part_of_speech: str = "", memo: str = ""):
        """카드 뒷면(한글/품사/메모) 설정."""
        lines = []
        if korean_meaning:
            lines.append(korean_meaning)
        if part_of_speech:
            lines.append(f"[품사] {part_of_speech}")
        if memo:
            lines.append(f"[메모] {memo}")
        self.back_label.setText("\n".join(lines) or "(정보 없음)")

    def reveal_front(self):
        """앞면 보기."""
        self._toggle_card(show_front=True)

    def reveal_back(self):
        """뒷면 보기."""
        self._toggle_card(show_front=False)

    def update_progress(self, index: int, total: int, correct: int, wrong: int):
        """진행 정보/정답률 라벨 갱신."""
        index = max(0, index)
        total = max(0, total)
        tried = correct + wrong
        rate = int(round((correct / tried) * 100)) if tried else 0
        self.progress_label.setText(f"{index}/{total} · 정답 {correct} · 오답 {wrong} · 정확도 {rate}%")

    def current_category(self) -> str:
        return self.category_combo.currentText()

    def current_session_size(self) -> int:
        try:
            return int(self.size_combo.currentText())
        except Exception:
            return SESSION_SIZES_DEFAULT[0]

    def set_enabled_session_controls(self, enabled: bool):
        """세션 시작 전/중 컨트롤 가능 여부 전환."""
        self.category_combo.setEnabled(enabled)
        self.size_combo.setEnabled(enabled)
        self.start_btn.setEnabled(enabled)

    def set_enabled_learning_controls(self, enabled: bool):
        """학습 중 컨트롤 가능 여부 전환."""
        for w in (self.reveal_btn, self.correct_btn, self.wrong_btn, self.prev_btn, self.next_btn, self.tts_btn):
            w.setEnabled(enabled)

    # -----------------------
    # UI
    # -----------------------
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        # 상단 컨트롤 바
        top = QHBoxLayout()
        top.setSpacing(8)

        cat_lbl = QLabel("카테고리:")
        self.category_combo = QComboBox()
        size_lbl = QLabel("세션 크기:")
        self.size_combo = QComboBox()
        self.start_btn = QPushButton("시작")

        try:
            for w in (cat_lbl, size_lbl):
                w.setFont(QFont("맑은 고딕", 10))
        except Exception:
            pass

        top.addWidget(cat_lbl)
        top.addWidget(self.category_combo, 1)
        top.addSpacing(12)
        top.addWidget(size_lbl)
        top.addWidget(self.size_combo)
        top.addSpacing(12)
        top.addWidget(self.start_btn)

        # 카드 영역
        card = QFrame()
        card.setFrameShape(QFrame.StyledPanel)
        card.setMinimumHeight(260)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 24, 24, 24)
        card_layout.setSpacing(8)

        self.front_label = QLabel("")
        self.front_label.setAlignment(Qt.AlignCenter)
        self.back_label = QLabel("")
        self.back_label.setAlignment(Qt.AlignCenter)

        try:
            self.front_label.setFont(QFont("맑은 고딕", 28, QFont.Bold))
            self.back_label.setFont(QFont("맑은 고딕", 16))
        except Exception:
            pass

        card_layout.addWidget(self.front_label, 3)
        card_layout.addWidget(self.back_label, 2)
        self._toggle_card(show_front=True)

       # 하단 버튼 바
        btn = QHBoxLayout()
        btn.setSpacing(8)

        self.reveal_btn = QPushButton("정답 보기")
        self.correct_btn = QPushButton("정답")
        self.wrong_btn = QPushButton("오답")
        self.prev_btn = QPushButton("이전")
        self.next_btn = QPushButton("다음")
        self.tts_btn = QPushButton("발음")

        btn.addWidget(self.reveal_btn)
        btn.addWidget(self.correct_btn)
        btn.addWidget(self.wrong_btn)
        btn.addItem(QSpacerItem(20, 10, QSizePolicy.Expanding, QSizePolicy.Minimum))
        btn.addWidget(self.prev_btn)
        btn.addWidget(self.next_btn)
        btn.addWidget(self.tts_btn)

        self._toggle_card(show_front=True)

        # 진행 라벨
        self.progress_label = QLabel("0/0 · 정답 0 · 오답 0 · 정확도 0%")
        try:
            self.progress_label.setFont(QFont("맑은 고딕", 10))
        except Exception:
            pass

        # 루트 배치
        root.addLayout(top)
        root.addWidget(card)
        root.addLayout(btn)
        root.addWidget(self.progress_label)

        # 초기값
        self.set_categories([])
        self.set_session_sizes()
        self.set_enabled_learning_controls(False)

    def _wire_events(self):
        self.start_btn.clicked.connect(lambda: self.startClicked.emit(self.current_category(), self.current_session_size()))
        self.reveal_btn.clicked.connect(self._on_reveal_clicked)
        self.correct_btn.clicked.connect(self.correctClicked.emit)
        self.wrong_btn.clicked.connect(self.wrongClicked.emit)
        self.prev_btn.clicked.connect(self.prevClicked.emit)
        self.next_btn.clicked.connect(self.nextClicked.emit)
        self.tts_btn.clicked.connect(self.ttsClicked.emit)

    # -----------------------
    # Internal
    # -----------------------
    def _toggle_card(self, show_front: bool):
        self._front_shown = bool(show_front)
        self.front_label.setVisible(self._front_shown)
        self.back_label.setVisible(not self._front_shown)
        if hasattr(self, "reveal_btn"):  # ← 방어
            self.reveal_btn.setText("정답 보기" if self._front_shown else "정답 숨기기")


    def _on_reveal_clicked(self):
        if self._front_shown:
            self.reveal_back()
        else:
            self.reveal_front()
        self.revealClicked.emit()
