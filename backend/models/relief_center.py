from dataclasses import dataclass

from . import Repository

ITEMS = ("food", "water", "medicine", "tents")


@dataclass
class ReliefCenter:
    id: int
    name: str
    location: str
    food: int
    water: int
    medicine: int
    tents: int

    @classmethod
    def from_row(cls, row):
        return cls(row["id"], row["name"], row["location"], row["food"],
                   row["water"], row["medicine"], row["tents"])

    def has_stock(self):
        return any(getattr(self, item) > 0 for item in ITEMS)


class ReliefCenterRepo(Repository):
    table = "relief_centers"
    columns = ["name", "location", "food", "water", "medicine", "tents"]

    @classmethod
    def deduct(cls, conn, center_id, amounts):
        conn.execute(
            "UPDATE relief_centers SET food = food - ?, water = water - ?, "
            "medicine = medicine - ?, tents = tents - ? WHERE id = ?",
            (amounts["food"], amounts["water"], amounts["medicine"],
             amounts["tents"], center_id),
        )
        conn.commit()
