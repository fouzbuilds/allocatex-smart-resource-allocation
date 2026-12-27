from dataclasses import dataclass

from ..database import row_to_dict, rows_to_dicts


@dataclass
class Dispatch:
    id: int
    village_name: str
    center_name: str
    food: int
    water: int
    medicine: int
    tents: int
    distance: float
    path: str
    status: str


def create_dispatch(conn, data):
    cur = conn.execute(
        "INSERT INTO dispatches (village_id, center_id, village_name, center_name, "
        "food, water, medicine, tents, distance, path, status) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (data["village_id"], data["center_id"], data["village_name"], data["center_name"],
         data["food"], data["water"], data["medicine"], data["tents"],
         data["distance"], data["path"], data.get("status", "dispatched")),
    )
    conn.commit()
    return get_dispatch(conn, cur.lastrowid)


def get_dispatch(conn, dispatch_id):
    row = row_to_dict(conn.execute(
        "SELECT * FROM dispatches WHERE id = ?", (dispatch_id,)).fetchone())
    return shape(row) if row else None


def all_dispatches(conn):
    return [shape(r) for r in rows_to_dicts(
        conn.execute("SELECT * FROM dispatches ORDER BY id DESC"))]


def shape(row):
    """API shape: path as list of names."""
    out = dict(row)
    out["path"] = [p for p in str(out.get("path", "")).split(" > ") if p]
    return out
