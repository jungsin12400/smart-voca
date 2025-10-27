# 2025-10-27 - Smart Vocab - 메인 윈도우
# 파일 위치: views/main_window.py - v1
# 목적: 탭 기반 메인 윈도우 구성 및 상태바/플레이스홀더 탭 제공

from PyQt5.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QVBoxLayout, QLabel, QStatusBar
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import logging

logger = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    """메인 윈도우 클래스"""

    def __init__(self):
        """초기화"""
        super().__init__()
        self.init_ui()
        logger.info("메인 윈도우 초기화 완료")

    def init_ui(self):
        """UI 초기화"""
        # 윈도우 기본 설정
        self.setWindowTitle("Smart Vocab - 단어장 프로그램")
        self.setGeometry(100, 100, 1200, 800)

        # 중앙 위젯으로 탭 위젯 설정
        self.tab_widget = QTabWidget()
        self.setCentralWidget(self.tab_widget)

        # 탭 생성
        self.create_tabs()

        # 상태바 생성
        self.create_status_bar()

        logger.info("UI 초기화 완료")

    def create_tabs(self):
        """탭 생성"""
        # 1. 단어 관리 탭 (나중에 WordManagementView로 교체)
        self.word_management_tab = self.create_placeholder_tab("단어 관리")
        self.tab_widget.addTab(self.word_management_tab, "📝 단어 관리")

        # 2. 암기 학습 탭 (6단계에서 구현)
        self.learning_tab = self.create_placeholder_tab("암기 학습")
        self.tab_widget.addTab(self.learning_tab, "📚 암기 학습")

        # 3. 단어 시험 탭 (7단계에서 구현)
        self.test_tab = self.create_placeholder_tab("단어 시험")
        self.tab_widget.addTab(self.test_tab, "✏️ 단어 시험")

        # 4. 통계 탭 (8단계에서 구현)
        self.statistics_tab = self.create_placeholder_tab("통계")
        self.tab_widget.addTab(self.statistics_tab, "📊 통계")

        # 5. 설정 탭 (9단계에서 구현)
        self.settings_tab = self.create_placeholder_tab("설정")
        self.tab_widget.addTab(self.settings_tab, "⚙️ 설정")

        logger.info("5개 탭 생성 완료")

    def create_placeholder_tab(self, tab_name: str) -> QWidget:
        """
        임시 탭 생성 (추후 실제 View로 교체)

        Args:
            tab_name: 탭 이름
        Returns:
            QWidget
        """
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # 중앙 정렬 라벨
        label = QLabel(f"{tab_name}\n\n(준비 중)")
        label.setAlignment(Qt.AlignCenter)

        # 폰트 미설치 환경 대비: 설정 실패해도 예외 없이 넘어가도록
        try:
            label.setFont(QFont("맑은 고딕", 16))
        except Exception:
            pass

        layout.addWidget(label)
        return widget

    def create_status_bar(self):
        """상태바 생성"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Smart Vocab 실행 중")
        logger.info("상태바 생성 완료")

    def set_word_management_view(self, view: QWidget):
        """
        단어 관리 탭을 실제 View로 교체

        Args:
            view: WordManagementView 인스턴스
        """
        # 방어적: 0번 탭이 존재하면 제거
        if self.tab_widget.count() > 0:
            self.tab_widget.removeTab(0)

        # 새 탭 삽입 후 활성화
        self.tab_widget.insertTab(0, view, "📝 단어 관리")
        self.tab_widget.setCurrentIndex(0)

        logger.info("단어 관리 View 설정 완료")

    def update_status(self, message: str):
        """
        상태바 메시지 업데이트

        Args:
            message: 표시할 메시지
        """
        if hasattr(self, "status_bar") and self.status_bar:
            self.status_bar.showMessage(message)
