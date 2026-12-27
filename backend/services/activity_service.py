"""Activity feed: Stack gives most-recent-first ordering."""

from ..datastructures import Stack
from ..models.activity_log import log_activity, recent_activity


def record(conn, action, detail=""):
    log_activity(conn, action, detail)


def recent(conn, limit=10):
    stack = Stack()
    for entry in recent_activity(conn, limit=100):
        stack.push(entry)
    out = []
    while not stack.is_empty() and len(out) < limit:
        out.append(stack.pop())
    return out
