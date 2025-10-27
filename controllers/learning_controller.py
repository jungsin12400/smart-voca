# 2025-10-27 - Smart Vocab - 암기 학습 컨트롤러
# 파일 위치: controllers/learning_controller.py - v1
# 목적: LearningView <-> WordService 연결, 세션 진행/정답률 관리, 상태바 갱신

from typing import List, Dict, Any, Optional, TYPE_CHECKING
from PyQt5.QtCore import QObject, pyqtSlot
import logging
import random
from PyQt5.QtWidgets import QMessageBox

try:
    import pyttsx3
except Exception:
    pyttsx3 = None

if TYPE_CHECKING:
    from views.learning_view import LearningView
    from views.main_window import MainWindow

logger = logging.getLogger(__name__)

class LearningController(QObject):
    """
    암기 학습 컨트롤러
    - 세션 시작/이동/채점/표시 로직
    - WordService로부터 N개 단어 로드
    - MainWindow 상태바 업데이트
    """

    def __init__(self, view: "LearningView", main_window: "MainWindow",
                 word_service: Optional[Any] = None, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self.view = view
        self.main_window = main_window
        self.word_service = word_service

        # 세션 상태
        self._items: List[Dict[str, Any]] = []
        self._idx: int = 0
        self._correct: int = 0
        self._wrong: int = 0

        self._bind_signals()
        self._init_view()

    # ---------------------------
    # Setup
    # ---------------------------
    def _bind_signals(self) -> None:
        v = self.view
        v.startClicked.connect(self._on_start_clicked)
        v.revealClicked.connect(self._on_reveal_clicked)
        v.correctClicked.connect(self._on_correct_clicked)
        v.wrongClicked.connect(self._on_wrong_clicked)
        v.prevClicked.connect(self._on_prev_clicked)
        v.nextClicked.connect(self._on_next_clicked)
        v.ttsClicked.connect(self._on_tts_clicked)

    def _init_view(self) -> None:
        # 카테고리 초기화: WordService가 있으면 실제 카테고리, 없으면 기본 셋
        cats = self._safe_get_categories()
        self.view.set_categories(cats)
        self.view.set_enabled_learning_controls(False)
        self._status("학습 탭 준비 완료")

    # ---------------------------
    # Slots
    # ---------------------------
    @pyqtSlot(str, int)
    def _on_start_clicked(self, category_name: str, size: int) -> None:
        try:
            self._start_session(category_name, size)
            self._status(f"학습 시작: {category_name} / {size}개")
        except Exception:
            logger.exception("세션 시작 중 오류")
            self._status("오류: 세션을 시작하지 못했습니다.")

    @pyqtSlot()
    def _on_reveal_clicked(self) -> None:
        # View가 토글은 처리. 여기선 상태바만 간단 표기
        self._status("정답 보기/숨기기")

    @pyqtSlot()
    def _on_correct_clicked(self) -> None:
        if not self._items:
            return
        self._correct += 1
        self._advance(+1)

    @pyqtSlot()
    def _on_wrong_clicked(self) -> None:
        if not self._items:
            return
        self._wrong += 1
        self._advance(+1)

    @pyqtSlot()
    def _on_prev_clicked(self) -> None:
        if not self._items:
            return
        self._advance(-1)

    @pyqtSlot()
    def _on_next_clicked(self) -> None:
        if not self._items:
            return
        self._advance(+1)

    @pyqtSlot()
    def _on_tts_clicked(self) -> None:
        cur = self._current_item()
        word = cur.get("english_word", "") if cur else ""
        self._speak(word)


    # ---------------------------
    # Core
    # ---------------------------
    def _start_session(self, category_name: str, size: int) -> None:
        # 단어 로드
        items = self._fetch_words(category_name, size)
        # 초기화
        self._items = items or []
        self._idx = 0
        self._correct = 0
        self._wrong = 0
        self._tts_engine = None  # pyttsx3.Engine 또는 None

        # 컨트롤 상태
        if self._items:
            self.view.set_enabled_session_controls(False)
            self.view.set_enabled_learning_controls(True)
            self._render_current()
        else:
            self.view.set_enabled_session_controls(True)
            self.view.set_enabled_learning_controls(False)
            self._render_empty()

    def _advance(self, step: int) -> None:
        if not self._items:
            return
        self._idx += step
        # 범위 보정
        if self._idx < 0:
            self._idx = 0
            if self._idx >= len(self._items):
                self._idx = len(self._items) - 1
                self._render_current()
                self._finish_session()
                return

        self._render_current()

    def _render_current(self) -> None:
        cur = self._current_item()
        if not cur:
            self._render_empty()
            return
        # 카드 내용 설정
        self.view.set_card_front(cur.get("english_word", ""))
        self.view.set_card_back(
            cur.get("korean_meaning", ""),
            cur.get("part_of_speech", ""),
            cur.get("note", ""),
        )
        self._update_progress()

    def _render_empty(self) -> None:
        self.view.set_card_front("")
        self.view.set_card_back("(데이터 없음)")
        self.view.update_progress(0, 0, 0, 0)

    def _update_progress(self) -> None:
        self.view.update_progress(self._idx + 1, len(self._items), self._correct, self._wrong)

    def _current_item(self) -> Optional[Dict[str, Any]]:
        if not self._items or self._idx < 0 or self._idx >= len(self._items):
            return None
        return self._items[self._idx]

    # ---------------------------
    # Data fetching
    # ---------------------------
    def _fetch_words(self, category_name: str, size: int) -> List[Dict[str, Any]]:
        """
        WordService 우선 사용:
        - find_for_learning(category_name|None, limit) 가 있으면 사용
        - 아니면 search_words_for_ui("", category)로 전체 가져와서 무작위 샘플링
        반환 포맷은 UI 표준(dict)이어야 함
        """
        try:
            if self.word_service:
                # 1) 전용 API가 있으면 사용
                if hasattr(self.word_service, "find_for_learning"):
                    items = self.word_service.find_for_learning(
                        category_name=None if category_name == "전체" else category_name,
                        limit=size
                    ) or []
                else:
                    # 2) 호환: 전체/카테고리 목록 → 랜덤 샘플
                    items_full = self.word_service.search_words_for_ui(
                        query_text="",
                        category_name=None if category_name == "전체" else category_name
                    ) or []
                    if len(items_full) <= size:
                        items = items_full
                    else:
                        items = random.sample(items_full, size)
            else:
                items = []
        except Exception:
            logger.exception("학습 단어 로드 중 오류")
            items = []
        return items

    # ---------------------------
    # Utils
    # ---------------------------
    def _safe_get_categories(self) -> List[str]:
        try:
            if self.word_service and hasattr(self.word_service, "category_dao"):
                # category_dao가 있으면 실제 목록 시도
                dao = self.word_service.category_dao
                cats = [c.get("name", "") for c in (dao.get_all() or []) if c.get("name")]
                if cats:
                    return cats
        except Exception:
            logger.exception("카테고리 조회 실패")
        return ["교과서", "토익", "자작"]

    def _status(self, message: str) -> None:
        try:
            self.main_window.update_status(message)
        except Exception:
            logger.debug(f"[STATUS] {message}")

def _finish_session(self) -> None:
    """세션 종료 처리: 컨트롤 토글 + 요약 팝업 + 상태바"""
    # 컨트롤 상태 전환
    self.view.set_enabled_session_controls(True)
    self.view.set_enabled_learning_controls(False)

    # 요약 문자열
    total = len(self._items)
    correct, wrong = self._correct, self._wrong
    tried = correct + wrong
    rate = int(round((correct / tried) * 100)) if tried else 0
    msg = f"총 {total}개\n정답 {correct} · 오답 {wrong}\n정확도 {rate}%"

    # 팝업
    try:
        QMessageBox.information(self.view, "학습 요약", msg)
    except Exception:
        logger.info(f"[학습 요약] {msg}")

    # 상태바
    self._status(f"세션 종료: 정답 {correct}, 오답 {wrong}, 정확도 {rate}%")

def _ensure_tts(self):
    """pyttsx3 엔진을 지연 초기화."""
    if self._tts_engine is None and pyttsx3:
        eng = pyttsx3.init()  # Windows: SAPI5
        try:
            eng.setProperty("rate", 180)    # 말하기 속도
            eng.setProperty("volume", 1.0)  # 0.0~1.0
        except Exception:
            pass
        self._tts_engine = eng

def _speak(self, text: str) -> None:
    """TTS로 영어 단어 읽기 (미설치시 상태 메시지 안내)."""
    if not text:
        self._status("TTS: 읽을 단어가 없습니다.")
        return
    if not pyttsx3:
        self._status("TTS 모듈 미설치(pyttsx3). 가상환경에 설치해 주세요.")
        return
    try:
        self._ensure_tts()
        if not self._tts_engine:
            self._status("TTS 초기화 실패")
            return
        self._tts_engine.stop()     # 큐 정리
        self._tts_engine.say(text)  # 발화 추가
        self._tts_engine.runAndWait()
        self._status(f"TTS: {text}")
    except Exception:
        logger.exception("TTS 실행 오류")
        self._status("TTS 오류가 발생했습니다.")
