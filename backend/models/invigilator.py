from dataclasses import dataclass

from ..database import rows_to_dicts
from . import Repository


@dataclass
class Invigilator:
    id: int
    name: str
    department: str
    experience: int
    duties: int

    @classmethod
    def from_row(cls, row):
        return cls(row["id"], row["name"], row["department"], row["experience"], row["duties"])


class InvigilatorRepo(Repository):
    table = "invigilators"
    columns = ["name", "department", "experience", "duties"]


def all_duties(conn):
    return rows_to_dicts(conn.execute(
        "SELECT room_name, chief, assistant FROM duties ORDER BY id"
    ))


def replace_duties(conn, duties):
    conn.execute("DELETE FROM duties")
    conn.executemany(
        "INSERT INTO duties (room_id, room_name, chief, assistant) VALUES (?, ?, ?, ?)",
        [(d["room_id"], d["room_name"], d["chief"], d["assistant"]) for d in duties],
    )
    conn.commit()
