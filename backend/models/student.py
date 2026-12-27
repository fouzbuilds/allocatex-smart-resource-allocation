from dataclasses import dataclass

from . import Repository


@dataclass
class Student:
    id: int
    name: str
    roll: str
    section: str
    program: str

    @classmethod
    def from_row(cls, row):
        return cls(row["id"], row["name"], row["roll"], row["section"], row["program"])


class StudentRepo(Repository):
    table = "students"
    columns = ["name", "roll", "section", "program"]

    @classmethod
    def get_by_roll(cls, conn, roll):
        row = conn.execute("SELECT * FROM students WHERE roll = ?", (roll,)).fetchone()
        return dict(row) if row else None
