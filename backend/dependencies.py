"""FastAPI dependencies: DB connection and direct access.

AllocateX opens directly to the dashboard, so API calls run in a
fixed direct-access context without a username or password.
"""

from fastapi import Request

from .database import get_connection

DEMO_USER = {"id": 1, "username": "demo", "role": "admin"}


def get_db(request: Request):
    conn = get_connection(request.app.state.db_path)
    try:
        yield conn
    finally:
        conn.close()


def get_current_user():
    """Direct-access context (no login required)."""
    return dict(DEMO_USER)


def require_write(user=None):
    return dict(DEMO_USER)


def require_admin(user=None):
    return dict(DEMO_USER)
