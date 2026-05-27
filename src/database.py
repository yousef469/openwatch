import sqlite3
import threading
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "events.db"

_local = threading.local()


def _get_conn() -> sqlite3.Connection:
    if not hasattr(_local, "conn") or _local.conn is None:
        _local.conn = sqlite3.connect(str(DB_PATH))
        _local.conn.row_factory = sqlite3.Row
    return _local.conn


def init_db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = _get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            detections TEXT NOT NULL,
            snapshot_path TEXT,
            recording_path TEXT,
            notified INTEGER DEFAULT 0
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS frames (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            current_fps REAL,
            active_detections TEXT
        )
    """)
    conn.commit()


def log_event(detections: list[dict], snapshot_path: str | None = None,
              recording_path: str | None = None, notified: bool = False) -> int:
    conn = _get_conn()
    import json
    cur = conn.execute(
        "INSERT INTO events (timestamp, detections, snapshot_path, recording_path, notified) VALUES (?, ?, ?, ?, ?)",
        (datetime.utcnow().isoformat(), json.dumps(detections), snapshot_path, recording_path, int(notified)),
    )
    conn.commit()
    return cur.lastrowid


def log_frame(fps: float, active_detections: list[dict]):
    conn = _get_conn()
    import json
    conn.execute(
        "INSERT INTO frames (timestamp, current_fps, active_detections) VALUES (?, ?, ?)",
        (datetime.utcnow().isoformat(), fps, json.dumps(active_detections)),
    )
    conn.commit()


def get_events(limit: int = 50) -> list[dict]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    import json
    return [{**dict(r), "detections": json.loads(r["detections"])} for r in rows]


def update_event_recording(event_id: int, recording_path: str):
    conn = _get_conn()
    conn.execute(
        "UPDATE events SET recording_path = ? WHERE id = ?",
        (recording_path, event_id),
    )
    conn.commit()


def get_recent_fps(limit: int = 100) -> list[float]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT current_fps FROM frames ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    return [r["current_fps"] for r in rows if r["current_fps"] is not None]
