"""SQLite access layer (stdlib sqlite3 only, no ORM)."""

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roll TEXT UNIQUE NOT NULL,
    section TEXT NOT NULL,
    program TEXT NOT NULL DEFAULT 'BSAI'
);
CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    capacity INTEGER NOT NULL,
    rows INTEGER NOT NULL,
    cols INTEGER NOT NULL,
    building TEXT NOT NULL DEFAULT 'Main Block'
);
CREATE TABLE IF NOT EXISTS invigilators (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    experience INTEGER NOT NULL DEFAULT 0,
    duties INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS seating_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seed INTEGER,
    clashes INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS seating_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_id INTEGER NOT NULL,
    room_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    seat_no INTEGER NOT NULL,
    row INTEGER NOT NULL,
    col INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS duties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id INTEGER NOT NULL,
    room_name TEXT NOT NULL,
    chief TEXT,
    assistant TEXT
);
CREATE TABLE IF NOT EXISTS relief_centers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    location TEXT NOT NULL DEFAULT '',
    food INTEGER NOT NULL DEFAULT 0,
    water INTEGER NOT NULL DEFAULT 0,
    medicine INTEGER NOT NULL DEFAULT 0,
    tents INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS villages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    population INTEGER NOT NULL DEFAULT 0,
    urgency INTEGER NOT NULL DEFAULT 5,
    food_needed INTEGER NOT NULL DEFAULT 0,
    water_needed INTEGER NOT NULL DEFAULT 0,
    medicine_needed INTEGER NOT NULL DEFAULT 0,
    tents_needed INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'pending'
);
CREATE TABLE IF NOT EXISTS road_edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    target TEXT NOT NULL,
    weight REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS dispatches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    village_id INTEGER NOT NULL,
    center_id INTEGER NOT NULL,
    village_name TEXT NOT NULL,
    center_name TEXT NOT NULL,
    food INTEGER NOT NULL DEFAULT 0,
    water INTEGER NOT NULL DEFAULT 0,
    medicine INTEGER NOT NULL DEFAULT 0,
    tents INTEGER NOT NULL DEFAULT 0,
    distance REAL NOT NULL DEFAULT 0,
    path TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'dispatched',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS activity_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS visualizer_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL DEFAULT 1,
    topic TEXT NOT NULL,
    operations INTEGER NOT NULL DEFAULT 0 CHECK (operations >= 0),
    state TEXT NOT NULL DEFAULT '{}',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_visualizer_sessions_user_topic
    ON visualizer_sessions (user_id, topic);
"""


def get_connection(db_path):
    # FastAPI runs sync dependencies/endpoints in a threadpool, so the
    # connection may be created, used, and closed on different threads.
    # Each request still gets its own connection; check_same_thread=False
    # only permits that request-scoped handoff (the Flood Relief 500 bug).
    conn = sqlite3.connect(db_path, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


def init_db(db_path):
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def row_to_dict(row):
    return dict(row) if row is not None else None


def rows_to_dicts(rows):
    return [dict(r) for r in rows]
