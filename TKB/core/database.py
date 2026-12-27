"""CSDL SQLite nội bộ lưu trữ Thời khóa biểu theo Năm học, Học kỳ & Đợt xếp (Thêm, Sửa, Khóa, Xóa)."""

from __future__ import annotations

import json
import sqlite3
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from core.models import TkbProject
from core.storage import DATA_DIR

DB_PATH = DATA_DIR / "tkb_database.db"


@dataclass
class BatchSummary:
    id: int
    year_name: str
    semester: str
    batch_name: str
    effective_date: str
    status: str  # active | draft | archived
    is_locked: bool
    school_name: str
    classes_count: int
    teachers_count: int
    placed_periods: int
    total_periods: int
    hard_violations: int
    beauty_score: float
    updated_at: str


def _connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> Path:
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS school_years (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                is_active INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schedule_batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year_name TEXT NOT NULL,
                semester TEXT DEFAULT 'Học kỳ I',
                batch_name TEXT NOT NULL,
                effective_date TEXT DEFAULT '',
                status TEXT DEFAULT 'draft',
                is_locked INTEGER DEFAULT 0,
                school_name TEXT DEFAULT '',
                classes_count INTEGER DEFAULT 0,
                teachers_count INTEGER DEFAULT 0,
                placed_periods INTEGER DEFAULT 0,
                total_periods INTEGER DEFAULT 0,
                hard_violations INTEGER DEFAULT 0,
                beauty_score REAL DEFAULT 0.0,
                payload_json TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(year_name, batch_name)
            )
            """
        )
        # Tự động nâng cấp cột mới cho CSDL cũ nếu chưa có
        cols = {str(r["name"]) for r in conn.execute("PRAGMA table_info(schedule_batches)").fetchall()}
        if "is_locked" not in cols:
            conn.execute("ALTER TABLE schedule_batches ADD COLUMN is_locked INTEGER DEFAULT 0")
        if "semester" not in cols:
            conn.execute("ALTER TABLE schedule_batches ADD COLUMN semester TEXT DEFAULT 'Học kỳ I'")
        conn.commit()
    return db_path


def ensure_year(year_name: str, db_path: Path = DB_PATH) -> None:
    y = (year_name or "2026 - 2027").strip()
    now = datetime.now().isoformat(timespec="seconds")
    init_db(db_path)
    with _connect(db_path) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO school_years (name, is_active, created_at) VALUES (?, 0, ?)",
            (y, now),
        )
        conn.commit()


def list_years(db_path: Path = DB_PATH) -> list[str]:
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute("SELECT name FROM school_years ORDER BY name DESC").fetchall()
        return [str(r["name"]) for r in rows]


def is_batch_locked_by_key(year_name: str, batch_name: str, db_path: Path = DB_PATH) -> bool:
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT is_locked FROM schedule_batches WHERE year_name = ? AND batch_name = ?",
            (year_name.strip(), batch_name.strip()),
        ).fetchone()
        return bool(row and int(row["is_locked"] or 0) == 1)


def save_batch(project: TkbProject, status: str | None = None, db_path: Path = DB_PATH) -> int:
    """Lưu (thêm mới hoặc cập nhật) đợt xếp hiện tại vào CSDL SQLite.
    Nếu đợt đã bị KHÓA (`is_locked=1`) thì bảo vệ không ghi đè và trả về ID đợt.
    """
    init_db(db_path)
    y = (project.school.school_year or "2026 - 2027").strip()
    sem = (getattr(project.school, "semester", "") or "Học kỳ I").strip()
    b = (project.school.batch_name or "Học kỳ I - Đợt 1").strip()
    eff = (project.school.effective_date or "").strip()
    ensure_year(y, db_path)

    res = project.result
    placed = res.placed_periods if res else 0
    total = res.total_required_periods if res else project.total_assigned_periods()
    hard_v = res.audit.hard_violations if (res and res.audit) else 0
    score = float(res.audit.score) if (res and res.audit) else 0.0
    payload = json.dumps(project.to_dict(), ensure_ascii=False)
    now = datetime.now().isoformat(timespec="seconds")

    with _connect(db_path) as conn:
        existing = conn.execute(
            "SELECT id, status, is_locked FROM schedule_batches WHERE year_name = ? AND batch_name = ?",
            (y, b),
        ).fetchone()
        if existing:
            bid = int(existing["id"])
            if int(existing["is_locked"] or 0) == 1:
                return bid  # Bảo vệ đợt đã khóa không bị ghi đè tự động
            eff_status = status if status is not None else str(existing["status"] or "draft")
            conn.execute(
                """
                UPDATE schedule_batches
                SET semester=?, effective_date=?, status=?, school_name=?, classes_count=?, teachers_count=?,
                    placed_periods=?, total_periods=?, hard_violations=?, beauty_score=?,
                    payload_json=?, updated_at=?
                WHERE id=?
                """,
                (
                    sem, eff, eff_status, project.school.school_name,
                    len(project.classes), len(project.teachers),
                    placed, total, hard_v, score, payload, now, bid,
                ),
            )
            conn.commit()
            return bid
        else:
            cnt_row = conn.execute("SELECT COUNT(*) AS c FROM schedule_batches").fetchone()
            eff_status = status if status is not None else ("active" if int(cnt_row["c"]) == 0 else "draft")
            cur = conn.execute(
                """
                INSERT INTO schedule_batches (
                    year_name, semester, batch_name, effective_date, status, is_locked, school_name,
                    classes_count, teachers_count, placed_periods, total_periods,
                    hard_violations, beauty_score, payload_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    y, sem, b, eff, eff_status, project.school.school_name,
                    len(project.classes), len(project.teachers),
                    placed, total, hard_v, score, payload, now,
                ),
            )
            conn.commit()
            return int(cur.lastrowid or 0)


def list_batches(year_name: str = "", db_path: Path = DB_PATH) -> list[BatchSummary]:
    init_db(db_path)
    with _connect(db_path) as conn:
        if year_name.strip():
            rows = conn.execute(
                """
                SELECT id, year_name, semester, batch_name, effective_date, status, is_locked, school_name,
                       classes_count, teachers_count, placed_periods, total_periods,
                       hard_violations, beauty_score, updated_at
                FROM schedule_batches
                WHERE year_name = ?
                ORDER BY CASE WHEN status='active' THEN 0 ELSE 1 END, updated_at DESC
                """,
                (year_name.strip(),),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, year_name, semester, batch_name, effective_date, status, is_locked, school_name,
                       classes_count, teachers_count, placed_periods, total_periods,
                       hard_violations, beauty_score, updated_at
                FROM schedule_batches
                ORDER BY year_name DESC, CASE WHEN status='active' THEN 0 ELSE 1 END, updated_at DESC
                """
            ).fetchall()
        return [
            BatchSummary(
                id=int(r["id"]),
                year_name=str(r["year_name"]),
                semester=str(r["semester"] or "Học kỳ I"),
                batch_name=str(r["batch_name"]),
                effective_date=str(r["effective_date"] or ""),
                status=str(r["status"] or "draft"),
                is_locked=bool(int(r["is_locked"] or 0)),
                school_name=str(r["school_name"] or ""),
                classes_count=int(r["classes_count"] or 0),
                teachers_count=int(r["teachers_count"] or 0),
                placed_periods=int(r["placed_periods"] or 0),
                total_periods=int(r["total_periods"] or 0),
                hard_violations=int(r["hard_violations"] or 0),
                beauty_score=float(r["beauty_score"] or 0.0),
                updated_at=str(r["updated_at"] or ""),
            )
            for r in rows
        ]


def load_batch(batch_id: int, db_path: Path = DB_PATH) -> TkbProject:
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute("SELECT payload_json FROM schedule_batches WHERE id = ?", (batch_id,)).fetchone()
        if not row:
            raise ValueError(f"Không tìm thấy đợt xếp ID={batch_id} trong CSDL.")
        return TkbProject.from_dict(json.loads(str(row["payload_json"])))


def load_active_or_latest_batch(db_path: Path = DB_PATH) -> tuple[int, TkbProject] | None:
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute(
            """
            SELECT id, payload_json FROM schedule_batches
            ORDER BY CASE WHEN status='active' THEN 0 ELSE 1 END, updated_at DESC
            LIMIT 1
            """
        ).fetchone()
        if not row:
            return None
        return int(row["id"]), TkbProject.from_dict(json.loads(str(row["payload_json"])))


def set_active_batch(batch_id: int, db_path: Path = DB_PATH) -> None:
    init_db(db_path)
    with _connect(db_path) as conn:
        conn.execute("UPDATE schedule_batches SET status = 'draft' WHERE status = 'active'")
        conn.execute("UPDATE schedule_batches SET status = 'active' WHERE id = ?", (batch_id,))
        conn.commit()


def set_batch_locked(batch_id: int, locked: bool, db_path: Path = DB_PATH) -> None:
    init_db(db_path)
    with _connect(db_path) as conn:
        conn.execute("UPDATE schedule_batches SET is_locked = ? WHERE id = ?", (1 if locked else 0, batch_id))
        conn.commit()


def update_batch_meta(
    batch_id: int,
    year_name: str,
    semester: str,
    batch_name: str,
    effective_date: str,
    db_path: Path = DB_PATH,
) -> TkbProject:
    """Sửa thông tin đợt xếp (Năm học, Học kỳ, Tên đợt, Ngày áp dụng). Chặn nếu đợt đang bị khóa."""
    init_db(db_path)
    ensure_year(year_name, db_path)
    with _connect(db_path) as conn:
        row = conn.execute("SELECT is_locked, payload_json FROM schedule_batches WHERE id = ?", (batch_id,)).fetchone()
        if not row:
            raise ValueError("Không tìm thấy đợt cần sửa.")
        if int(row["is_locked"] or 0) == 1:
            raise ValueError("Đợt này đang bị KHÓA. Hãy bấm 'Mở khóa đợt' trước khi sửa.")
        proj = TkbProject.from_dict(json.loads(str(row["payload_json"])))
        proj.school.school_year = year_name.strip() or proj.school.school_year
        proj.school.semester = semester.strip() or "Học kỳ I"
        proj.school.batch_name = batch_name.strip() or proj.school.batch_name
        proj.school.effective_date = effective_date.strip()
        payload = json.dumps(proj.to_dict(), ensure_ascii=False)
        now = datetime.now().isoformat(timespec="seconds")
        conn.execute(
            """
            UPDATE schedule_batches
            SET year_name=?, semester=?, batch_name=?, effective_date=?, payload_json=?, updated_at=?
            WHERE id=?
            """,
            (proj.school.school_year, proj.school.semester, proj.school.batch_name, proj.school.effective_date, payload, now, batch_id),
        )
        conn.commit()
        return proj


def delete_batch(batch_id: int, db_path: Path = DB_PATH) -> None:
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute("SELECT is_locked FROM schedule_batches WHERE id = ?", (batch_id,)).fetchone()
        if row and int(row["is_locked"] or 0) == 1:
            raise ValueError("Đợt này đang bị KHÓA để bảo vệ. Hãy bấm 'Mở khóa đợt' trước khi xóa.")
        conn.execute("DELETE FROM schedule_batches WHERE id = ?", (batch_id,))
        conn.commit()


def clone_batch(
    source_batch_id: int,
    new_year: str,
    new_batch_name: str,
    effective_date: str = "",
    keep_result: bool = True,
    semester: str = "",
    db_path: Path = DB_PATH,
) -> tuple[int, TkbProject]:
    """Nhân bản toàn bộ dữ liệu (2 điểm trường, lớp, GV, phân công, ràng buộc) sang đợt mới."""
    src = load_batch(source_batch_id, db_path)
    cloned = deepcopy(src)
    cloned.school.school_year = new_year.strip() or src.school.school_year
    if semester.strip():
        cloned.school.semester = semester.strip()
    cloned.school.batch_name = new_batch_name.strip()
    if effective_date.strip():
        cloned.school.effective_date = effective_date.strip()
    if not keep_result:
        cloned.result = None
        cloned.portfolio = []
    new_id = save_batch(cloned, status="draft", db_path=db_path)
    return new_id, cloned
