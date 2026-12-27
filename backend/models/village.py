from dataclasses import dataclass

from . import Repository


@dataclass
class Village:
    id: int
    name: str
    population: int
    urgency: int
    food_needed: int
    water_needed: int
    medicine_needed: int
    tents_needed: int
    status: str

    @classmethod
    def from_row(cls, row):
        return cls(row["id"], row["name"], row["population"], row["urgency"],
                   row["food_needed"], row["water_needed"], row["medicine_needed"],
                   row["tents_needed"], row["status"])


class VillageRepo(Repository):
    table = "villages"
    columns = ["name", "population", "urgency", "food_needed", "water_needed",
               "medicine_needed", "tents_needed", "status"]

    @classmethod
    def mark_served(cls, conn, village_id):
        conn.execute("UPDATE villages SET status = 'served' WHERE id = ?", (village_id,))
        conn.commit()
