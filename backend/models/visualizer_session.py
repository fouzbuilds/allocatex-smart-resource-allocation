"""Saved data-structure visualizer practice sessions (one row per save).

`state` is stored as JSON text so the frontend can persist whatever
snapshot it needs (array contents, tree shape, step index, ...) without
a schema change per topic.
"""

import json
from dataclasses import dataclass

from ..database import rows_to_dicts
from . import Repository


@dataclass
class VisualizerSession:
    id: int
    user_id: int
    topic: str
    operations: int
    state: dict
    created_at: str
    updated_at: str

    @classmethod
    def from_row(cls, row):
        try:
            state = json.loads(row["state"] or "{}")
        except (TypeError, ValueError):
            state = {}
        if not isinstance(state, dict):
            state = {"value": state}
        return cls(row["id"], row["user_id"], row["topic"],
                   row["operations"], state,
                   row["created_at"], row["updated_at"])

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "topic": self.topic,
            "operations": self.operations,
            "state": self.state,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class VisualizerSessionRepo(Repository):
    table = "visualizer_sessions"
    columns = ["user_id", "topic", "operations", "state"]

    @classmethod
    def create_for_user(cls, conn, user_id, topic, operations, state):
        cur = conn.execute(
            "INSERT INTO visualizer_sessions (user_id, topic, operations, state) "
            "VALUES (?, ?, ?, ?)",
            (user_id, topic, operations, json.dumps(state or {})),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM visualizer_sessions WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return VisualizerSession.from_row(row).to_dict()

    @classmethod
    def list_for_user(cls, conn, user_id, limit=20):
        rows = conn.execute(
            "SELECT * FROM visualizer_sessions WHERE user_id = ? "
            "ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [VisualizerSession.from_row(r).to_dict() for r in rows]

    @classmethod
    def progress_rows(cls, conn, user_id):
        """Per-topic aggregates for one user (only topics practised)."""
        return rows_to_dicts(conn.execute(
            "SELECT topic, COUNT(*) AS sessions, "
            "COALESCE(SUM(operations), 0) AS operations, "
            "MAX(created_at) AS last_practiced "
            "FROM visualizer_sessions WHERE user_id = ? GROUP BY topic",
            (user_id,),
        ))
