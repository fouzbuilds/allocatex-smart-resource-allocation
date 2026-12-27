from dataclasses import dataclass

from ..database import rows_to_dicts


@dataclass
class ActivityLog:
    id: int
    action: str
    detail: str
    created_at: str


def log_activity(conn, action, detail=""):
    conn.execute("INSERT INTO activity_log (action, detail) VALUES (?, ?)",
                 (action, detail))
    conn.commit()


def recent_activity(conn, limit=20):
    return rows_to_dicts(conn.execute(
        "SELECT * FROM activity_log ORDER BY id ASC LIMIT ?", (limit,)))
