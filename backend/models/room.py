from dataclasses import dataclass

from . import Repository


@dataclass
class Room:
    id: int
    name: str
    capacity: int
    rows: int
    cols: int
    building: str

    @classmethod
    def from_row(cls, row):
        return cls(row["id"], row["name"], row["capacity"], row["rows"], row["cols"], row["building"])

    @property
    def seats(self):
        return min(self.capacity, self.rows * self.cols)


class RoomRepo(Repository):
    table = "rooms"
    columns = ["name", "capacity", "rows", "cols", "building"]
