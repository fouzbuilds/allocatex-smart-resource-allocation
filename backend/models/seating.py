from dataclasses import dataclass

from ..database import rows_to_dicts


@dataclass
class SeatAssignment:
    plan_id: int
    room_id: int
    student_id: int
    seat_no: int
    row: int
    col: int


def latest_plan(conn):
    row = conn.execute("SELECT * FROM seating_plans ORDER BY id DESC LIMIT 1").fetchone()
    return dict(row) if row else None


def assignments_for_plan(conn, plan_id):
    return rows_to_dicts(conn.execute(
        "SELECT a.*, s.name, s.roll, s.section, r.name AS room_name, "
        "r.rows AS room_rows, r.cols AS room_cols "
        "FROM seating_assignments a "
        "JOIN students s ON s.id = a.student_id "
        "JOIN rooms r ON r.id = a.room_id "
        "WHERE a.plan_id = ? ORDER BY a.room_id, a.seat_no",
        (plan_id,),
    ))


def save_plan(conn, seed, clashes, assignments):
    cur = conn.execute(
        "INSERT INTO seating_plans (seed, clashes) VALUES (?, ?)", (seed, clashes)
    )
    plan_id = cur.lastrowid
    conn.executemany(
        "INSERT INTO seating_assignments (plan_id, room_id, student_id, seat_no, row, col) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        [(plan_id, a.room_id, a.student_id, a.seat_no, a.row, a.col) for a in assignments],
    )
    conn.commit()
    return plan_id
