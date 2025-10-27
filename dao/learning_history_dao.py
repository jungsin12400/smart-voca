# 2025-10-27 - Smart Vocab - 학습 이력 DAO
# 파일 위치: dao/learning_history_dao.py - v1
# 목적: 학습 결과(정답/오답) 영속화 및 간단 통계 조회

import sqlite3
import os
import uuid
from typing import Optional, List, Dict, Any
import logging

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "smart_vocab.db")

class LearningHistoryDAO:
    """
    학습 이력 DAO
    - 테이블 스키마 보장
    - 단건/다건 insert
    - 간단 최근 통계 조회
    """

    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path or DEFAULT_DB_PATH
        self._ensure_schema()

    # -----------------------
    # Schema
    # -----------------------
    def _ensure_schema(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            # NOTE: 한 쿼리 안에 빈 줄 넣지 않기(프로젝트 규칙)
            cur.execute(
                "CREATE TABLE IF NOT EXISTS learning_history ("
                "history_id     INTEGER PRIMARY KEY AUTOINCREMENT,"
                "session_id     TEXT,"
                "word_id        INTEGER NOT NULL,"
                "result         INTEGER NOT NULL,"  # 1=정답, 0=오답
                "studied_at     TEXT DEFAULT (datetime('now','localtime'))"
                ")"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_learning_history_word_id ON learning_history(word_id)"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_learning_history_session_id ON learning_history(session_id)"
            )
            conn.commit()
        logger.info("learning_history 스키마 보장 완료")

    # -----------------------
    # Insert
    # -----------------------
    def new_session_id(self) -> str:
        """세션 식별용 UUID 문자열 생성."""
        return str(uuid.uuid4())

    def insert(self, word_id: int, result: int, session_id: Optional[str] = None) -> int:
        """학습 결과 1건 기록. result: 1(정답) / 0(오답)"""
        if result not in (0, 1):
            raise ValueError("result는 0(오답) 또는 1(정답)만 허용됩니다.")
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO learning_history(session_id, word_id, result) VALUES (?,?,?)",
                (session_id, int(word_id), int(result))
            )
            conn.commit()
            return cur.lastrowid

    def insert_many(self, items: List[Dict[str, Any]], session_id: Optional[str] = None) -> int:
        """
        여러 건 기록. items 예: [{"word_id": 3, "result": 1}, ...]
        반환: 실제로 기록된 건수
        """
        rows = []
        for it in items or []:
            wid = it.get("word_id")
            res = it.get("result")
            if isinstance(wid, int) and res in (0, 1):
                rows.append((session_id, wid, int(res)))
        if not rows:
            return 0
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.executemany(
                "INSERT INTO learning_history(session_id, word_id, result) VALUES (?,?,?)",
                rows
            )
            conn.commit()
            return cur.rowcount

    # -----------------------
    # Query (간단 통계)
    # -----------------------
    def recent_summary(self, limit: int = 50) -> Dict[str, int]:
        """최근 N건 기준 정답/오답 요약 반환."""
        limit = max(1, int(limit or 50))
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT result, COUNT(*) FROM (SELECT result FROM learning_history ORDER BY history_id DESC LIMIT ?) GROUP BY result",
                (limit,)
            )
            rows = cur.fetchall()
        summary = {0: 0, 1: 0}
        for res, cnt in rows:
            summary[int(res)] = int(cnt)
        return {"correct": summary[1], "wrong": summary[0]}

    def word_wrong_count(self, word_id: int) -> int:
        """특정 단어의 누적 오답 수."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT COUNT(*) FROM learning_history WHERE word_id=? AND result=0",
                (int(word_id),)
            )
            (cnt,) = cur.fetchone()
            return int(cnt)
