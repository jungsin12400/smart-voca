# 2025-10-27 - Smart Vocab - 앱 진입점(부트스트랩) - FIX: QApplication 이후에만 QWidget 생성
# 파일 위치: main.py - v2

# --- runtime sys.path safeguard (가장 위에 유지) ---
import os, sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
# ---------------------------------------------------

import logging
from datetime import datetime

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

# ✅ import만 한다 (여기서 객체 만들지 말 것!)
from views.main_window import MainWindow
from views.word_management_view import WordManagementView
from views.learning_view import LearningView
from controllers.word_controller import WordController
from controllers.learning_controller import LearningController

# (선택) 서비스/DAO 준비
# from dao.word_dao import WordDAO
# from dao.category_dao import CategoryDAO
# from utils import validator
# from services.word_service import WordService

def _setup_logging() -> logging.Logger:
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter("[%(levelname)s] %(name)s - %(message)s"))
    import os as _os
    _os.makedirs("logs", exist_ok=True)
    from datetime import datetime as _dt
    fh = logging.FileHandler(_dt.now().strftime("logs/app_%Y%m%d.log"), encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s:%(lineno)d - %(message)s"))
    # 중복 방지
    if not root.handlers:
        root.addHandler(ch); root.addHandler(fh)
    return logging.getLogger(__name__)

def main() -> int:
    logger = _setup_logging()

    # ✅ 앱을 "먼저" 만든다
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setApplicationName("Smart Vocab")
    app.setOrganizationName("SmartVocab")

    # ✅ 이제부터 QWidget 생성
    mw = MainWindow()

    # (선택) 실제 서비스 주입
    # word_dao = WordDAO(); category_dao = CategoryDAO()
    # word_service = WordService(word_dao, category_dao, validator)
    word_service = None  # 서비스 아직이면 None도 OK

    # 단어관리 탭
    word_view = WordManagementView()
    WordController(view=word_view, main_window=mw, word_service=word_service, category_service=None)
    mw.set_word_management_view(word_view)

    # 학습 탭 교체
    learn_view = LearningView()
    LearningController(view=learn_view, main_window=mw, word_service=word_service)
    try:
        mw.tab_widget.removeTab(1)  # 기존 플레이스홀더 제거
    except Exception:
        pass
    mw.tab_widget.insertTab(1, learn_view, "📚 암기 학습")

    mw.show()
    logger.info("애플리케이션 시작")
    return app.exec_()

if __name__ == "__main__":
    sys.exit(main())
