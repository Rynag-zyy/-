import json
import logging
import sqlite3
import threading
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger("app.storage.sqlite")


class SQLiteStore:
    """SQLite 存储用户历史行程记录。"""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._lock = threading.Lock()
        self._init_db()

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._lock, self._conn() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS plans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    destination TEXT NOT NULL,
                    days INTEGER,
                    budget REAL,
                    plan_json TEXT NOT NULL,
                    created_at REAL
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_plans_session ON plans(session_id)")
            conn.commit()

    def save_plan(self, session_id: str, destination: str, days: int, budget: float, plan: Dict[str, Any]) -> int:
        with self._lock, self._conn() as conn:
            cur = conn.execute(
                "INSERT INTO plans(session_id, destination, days, budget, plan_json, created_at) VALUES(?,?,?,?,?,?)",
                (session_id, destination, days, budget, json.dumps(plan, ensure_ascii=False), time.time()),
            )
            conn.commit()
            return int(cur.lastrowid)

    def list_plans(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        with self._lock, self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM plans WHERE session_id=? ORDER BY id DESC LIMIT ?",
                (session_id, limit),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_plan(self, plan_id: int) -> Optional[Dict[str, Any]]:
        with self._lock, self._conn() as conn:
            row = conn.execute("SELECT * FROM plans WHERE id=?", (plan_id,)).fetchone()
        return dict(row) if row else None