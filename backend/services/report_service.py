"""Dashboard + reports. BST gives the invigilator experience leaderboard."""

import csv
import io

from ..datastructures import BST
from ..models.dispatch import all_dispatches
from ..models.inventory import low_inventory
from ..models.invigilator import InvigilatorRepo
from ..models.relief_center import ReliefCenterRepo
from ..models.room import RoomRepo
from ..models.seating import assignments_for_plan, latest_plan
from ..models.student import StudentRepo
from ..models.village import VillageRepo
from . import activity_service, relief_engine


def dashboard(conn):
    rooms = RoomRepo.all(conn)
    plan = latest_plan(conn)
    seats_filled = len(assignments_for_plan(conn, plan["id"])) if plan else 0
    return {
        "students": StudentRepo.count(conn),
        "rooms": len(rooms),
        "seats_total": sum(min(r["capacity"], r["rows"] * r["cols"]) for r in rooms),
        "seats_filled": seats_filled,
        "invigilators": InvigilatorRepo.count(conn),
        "relief_centers": ReliefCenterRepo.count(conn),
        "villages": VillageRepo.count(conn),
        "dispatches": len(all_dispatches(conn)),
        "low_inventory": low_inventory(conn),
        "recent_activity": activity_service.recent(conn, 10),
        "clashes": plan["clashes"] if plan else 0,
        "urgent_villages": relief_engine.urgent_villages(conn, 5),
    }


def summary(conn):
    data = dashboard(conn)
    villages = VillageRepo.all(conn)
    dispatches = all_dispatches(conn)
    bst = BST()
    for inv in InvigilatorRepo.all(conn):
        bst.insert(inv["experience"], inv["name"])
    data["seating"] = {
        "allocated": data["seats_filled"],
        "unallocated": data["students"] - data["seats_filled"],
        "clashes": data["clashes"],
    }
    data["relief"] = {
        "villages_served": sum(1 for v in villages if v["status"] == "served"),
        "villages_pending": sum(1 for v in villages if v["status"] != "served"),
        "total_dispatched": {
            item: sum(d[item] for d in dispatches)
            for item in ("food", "water", "medicine", "tents")
        },
    }
    data["invigilator_leaderboard"] = [
        {"name": name, "experience": exp} for exp, name in bst.sorted_desc()
    ]
    return data


def seating_csv(conn):
    plan = latest_plan(conn)
    rows = assignments_for_plan(conn, plan["id"]) if plan else []
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["room", "seat_no", "row", "col", "name", "roll", "section"])
    for r in rows:
        writer.writerow([r["room_name"], r["seat_no"], r["row"], r["col"],
                         r["name"], r["roll"], r["section"]])
    return buf.getvalue()


def dispatches_csv(conn):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "village", "center", "food", "water", "medicine",
                     "tents", "distance_km", "path", "status"])
    for d in all_dispatches(conn):
        writer.writerow([d["id"], d["village_name"], d["center_name"], d["food"],
                         d["water"], d["medicine"], d["tents"], d["distance"],
                         " > ".join(d["path"]), d["status"]])
    return buf.getvalue()
