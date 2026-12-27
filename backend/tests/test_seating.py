import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.tests.test_api import auth


@pytest.fixture()
def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "seating.db")))


def test_generate_allocates_all_with_zero_clashes(client):
    admin = auth(client)
    res = client.post("/api/seating/generate", json={"seed": 7}, headers=admin)
    assert res.status_code == 200, res.text
    plan = res.json()
    assert plan["allocated"] == 60 and plan["unallocated"] == 0
    assert plan["clashes"] == 0
    assert len(plan["rooms"]) == 3
    seats = [s for r in plan["rooms"] for s in r["seats"]]
    assert len({s["student_id"] for s in seats}) == 60
    # verify no same-section left/upper neighbours anywhere
    for room in plan["rooms"]:
        grid = {(s["row"], s["col"]): s["section"] for s in room["seats"]}
        for (row, col), section in grid.items():
            assert grid.get((row, col + 1)) != section
            assert grid.get((row + 1, col)) != section
    assert len(plan["duties"]) == 3
    assert all(d["chief"] and d["assistant"] for d in plan["duties"])


def test_generate_deterministic_and_plan_endpoint(client):
    admin = auth(client)
    first = client.post("/api/seating/generate", json={"seed": 3},
                        headers=admin).json()
    second = client.post("/api/seating/generate", json={"seed": 3},
                         headers=admin).json()
    rolls = lambda p: [s["roll"] for r in p["rooms"] for s in r["seats"]]
    assert rolls(first) == rolls(second)
    fetched = client.get("/api/seating/plan", headers=admin).json()
    assert fetched["allocated"] == 60 and fetched["rooms"]


def test_search_roll_hash_lookup(client):
    admin = auth(client)
    client.post("/api/seating/generate", json={}, headers=admin)
    res = client.get("/api/seating/search/BSAIM-A-25-48", headers=admin)
    assert res.status_code == 200
    body = res.json()
    assert body["student"]["name"] == "Muhammad Fouz Khan"
    assert body["room_name"] and body["seat_no"] >= 1
    assert set(body["neighbours"]) == {"left", "right", "front", "back"}
    assert isinstance(body["hash_bucket"], int)
    assert client.get("/api/seating/search/NOPE-404",
                      headers=admin).status_code == 404


def test_duties_allocate_experience_first(client):
    admin = auth(client)
    duties = client.post("/api/seating/duties/allocate",
                         headers=admin).json()["duties"]
    assert len(duties) == 3
    # most experienced teacher (14 yrs) chiefs the first room
    assert "Paracha" in duties[0]["chief"]
    fetched = client.get("/api/seating/duties", headers=admin).json()["duties"]
    assert fetched == duties


def test_checkin_queue_fifo(client):
    admin = auth(client)
    state = client.post("/api/seating/checkin/reset", headers=admin).json()
    assert len(state["waiting"]) == 60 and state["checked"] == []
    first_waiting = state["waiting"][0]
    nxt = client.post("/api/seating/checkin/next", headers=admin).json()
    assert nxt["checked_student"]["id"] == first_waiting["id"]
    assert len(nxt["waiting"]) == 59 and len(nxt["checked"]) == 1
    current = client.get("/api/seating/checkin", headers=admin).json()
    assert len(current["checked"]) == 1


def test_direct_generate_without_login(client):
    assert client.post("/api/seating/generate", json={}).status_code == 200
