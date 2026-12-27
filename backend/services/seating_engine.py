"""Exam seating engine.

Algorithm: shuffle within each section (deterministic seed), interleave
sections round-robin, then greedily fill seats checking left/upper
neighbours. Seat adjacency is modelled as a Graph to count clashes
(same-section neighbours). Invigilator duties use a PriorityQueue by
experience; roll lookup uses a HashMap; check-in uses a Queue.
"""

import random
import threading
from collections import defaultdict

from ..datastructures import Graph, HashMap, PriorityQueue, Queue, quick_sort
from ..models.invigilator import InvigilatorRepo, all_duties, replace_duties
from ..models.room import RoomRepo
from ..models.seating import SeatAssignment, assignments_for_plan, latest_plan, save_plan
from ..models.student import StudentRepo
from . import activity_service

# Serialises plan generation and duty allocation within this process.
_write_lock = threading.RLock()


def _interleave(students, seed):
    by_section = defaultdict(list)
    for s in students:
        by_section[s["section"]].append(s)
    rng = random.Random(seed)
    queues = []
    for section in sorted(by_section):
        group = list(by_section[section])
        rng.shuffle(group)
        q = Queue()
        for s in group:
            q.enqueue(s)
        queues.append(q)
    ordered = []
    while any(not q.is_empty() for q in queues):
        for q in queues:
            if not q.is_empty():
                ordered.append(q.dequeue())
    return ordered


def _count_clashes(placed):
    """placed: {(room_id,row,col): student}. Graph edges = right/down seats."""
    graph = Graph()
    for key in placed:
        graph.add_node(key)
    for (room_id, row, col) in placed:
        for nbr in [(room_id, row, col + 1), (room_id, row + 1, col)]:
            if nbr in placed:
                graph.add_edge((room_id, row, col), nbr)
    clashes = 0
    for u, v, _w in graph.edges():
        if placed[u]["section"] == placed[v]["section"]:
            clashes += 1
    return clashes


def _generate_plan(conn, seed=None):
    seed = 42 if seed is None else seed
    students = StudentRepo.all(conn)
    rooms = RoomRepo.all(conn)
    remaining = _interleave(students, seed)
    placed = {}
    assignments = []
    for room in rooms:
        seat_no = 0
        for row in range(1, room["rows"] + 1):
            for col in range(1, room["cols"] + 1):
                if seat_no >= min(room["capacity"], room["rows"] * room["cols"]):
                    break
                if not remaining:
                    break
                seat_no += 1
                left = placed.get((room["id"], row, col - 1))
                upper = placed.get((room["id"], row - 1, col))
                forbidden = {s["section"] for s in (left, upper) if s}
                # Greedy placement avoiding same-section neighbours.
                counts = defaultdict(int)
                for s in remaining:
                    counts[s["section"]] += 1
                allowed = [s for s in remaining if s["section"] not in forbidden]
                pick = (max(allowed, key=lambda s: counts[s["section"]])
                        if allowed else remaining[0])
                remaining.remove(pick)
                placed[(room["id"], row, col)] = pick
                assignments.append(SeatAssignment(0, room["id"], pick["id"],
                                                  seat_no, row, col))
    clashes = _count_clashes(placed)
    plan_id = save_plan(conn, seed, clashes, assignments)
    duties = allocate_duties(conn)
    activity_service.record(
        conn, "seating_generate",
        f"Plan {plan_id}: {len(assignments)} allocated, {clashes} clashes")
    return plan_payload(conn, plan_id, unallocated=len(remaining), duties=duties)


def generate_plan(conn, seed=None):
    with _write_lock:
        return _generate_plan(conn, seed)


def plan_payload(conn, plan_id=None, unallocated=None, duties=None):
    plan = None
    if plan_id is not None:
        row = conn.execute("SELECT * FROM seating_plans WHERE id = ?",
                           (plan_id,)).fetchone()
        plan = dict(row) if row else None
    else:
        plan = latest_plan(conn)
    if plan is None:
        return {"plan_id": None, "allocated": 0,
                "unallocated": StudentRepo.count(conn), "clashes": 0,
                "rooms": [], "duties": all_duties(conn)}
    rows = assignments_for_plan(conn, plan["id"])
    rooms_by_id = {}
    for r in rows:
        room = rooms_by_id.setdefault(r["room_id"], {
            "room_id": r["room_id"], "room_name": r["room_name"],
            "rows": r["room_rows"], "cols": r["room_cols"], "seats": []})
        room["seats"].append({
            "seat_no": r["seat_no"], "row": r["row"], "col": r["col"],
            "student_id": r["student_id"], "name": r["name"],
            "roll": r["roll"], "section": r["section"]})
    total_students = StudentRepo.count(conn)
    return {
        "plan_id": plan["id"],
        "allocated": len(rows),
        "unallocated": (total_students - len(rows)) if unallocated is None else unallocated,
        "clashes": plan["clashes"],
        "rooms": list(rooms_by_id.values()),
        "duties": duties if duties is not None else all_duties(conn),
    }


def _allocate_duties(conn):
    """Chief = most experienced invigilators first (PriorityQueue)."""
    rooms = RoomRepo.all(conn)
    invigilators = InvigilatorRepo.all(conn)
    pq = PriorityQueue()
    for inv in invigilators:
        # priority: experience, tie-break fewer existing duties
        pq.push(inv, inv["experience"] * 100 - inv["duties"])
    ranked = pq.drain()
    duties, counts = [], defaultdict(int)
    if ranked:
        for i, room in enumerate(rooms):
            chief = ranked[(2 * i) % len(ranked)]
            assistant = ranked[(2 * i + 1) % len(ranked)] if len(ranked) > 1 else None
            duties.append({"room_id": room["id"], "room_name": room["name"],
                           "chief": chief["name"],
                           "assistant": assistant["name"] if assistant else None})
            counts[chief["id"]] += 1
            if assistant:
                counts[assistant["id"]] += 1
    replace_duties(conn, duties)
    for inv in invigilators:
        conn.execute("UPDATE invigilators SET duties = ? WHERE id = ?",
                     (counts.get(inv["id"], 0), inv["id"]))
    conn.commit()
    activity_service.record(conn, "duties_allocate",
                            f"Duties allocated for {len(duties)} rooms")
    return [{"room_name": d["room_name"], "chief": d["chief"],
             "assistant": d["assistant"]} for d in duties]


def allocate_duties(conn):
    with _write_lock:
        return _allocate_duties(conn)


def search_roll(conn, roll):
    """HashMap roll -> seat lookup; neighbours from the seat grid."""
    plan = latest_plan(conn)
    if plan is None:
        return None
    rows = assignments_for_plan(conn, plan["id"])
    by_roll = HashMap()
    by_pos = {}
    for r in rows:
        by_roll.put(r["roll"], r)
        by_pos[(r["room_id"], r["row"], r["col"])] = r
    hit = by_roll.get(roll)
    if hit is None:
        return None

    def neighbour(row, col):
        n = by_pos.get((hit["room_id"], row, col))
        if not n:
            return None
        return {"name": n["name"], "roll": n["roll"], "section": n["section"],
                "seat_no": n["seat_no"]}

    return {
        "student": {"id": hit["student_id"], "name": hit["name"],
                    "roll": hit["roll"], "section": hit["section"]},
        "room_name": hit["room_name"],
        "seat_no": hit["seat_no"], "row": hit["row"], "col": hit["col"],
        "neighbours": {
            "left": neighbour(hit["row"], hit["col"] - 1),
            "right": neighbour(hit["row"], hit["col"] + 1),
            "front": neighbour(hit["row"] - 1, hit["col"]),
            "back": neighbour(hit["row"] + 1, hit["col"]),
        },
        "hash_bucket": by_roll.bucket_index(roll),
    }


class CheckinManager:
    """FIFO check-in queue (Queue DS), state held on app.state."""

    def __init__(self):
        self.waiting = Queue()
        self.checked = []
        self._lock = threading.RLock()

    def reset(self, conn):
        with self._lock:
            students = quick_sort(StudentRepo.all(conn), key=lambda s: s["roll"])
            self.waiting = Queue()
            for s in students:
                self.waiting.enqueue(s)
            self.checked = []
            return self.state()

    def next(self):
        with self._lock:
            student = self.waiting.dequeue()
            if student is not None:
                self.checked.append(student)
            state = self.state()
            state["checked_student"] = student
            return state

    def state(self):
        with self._lock:
            return {"waiting": self.waiting.to_list(),
                    "checked": list(self.checked)}
