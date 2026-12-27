import pytest
from fastapi.testclient import TestClient

from backend.main import create_app


@pytest.fixture()
def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "test.db")))


def auth(client, username=None, password=None):
    """Direct access: no login, no headers needed."""
    return {}


def test_health_and_root(client):
    assert client.get("/api/health").json() == {"status": "ok", "app": "AllocateX"}
    assert client.get("/").status_code == 200


def test_direct_dashboard_without_login(client):
    root = client.get("/")
    assert root.status_code == 200
    assert "loginForm" not in root.text and "Sign In" not in root.text
    data = client.get("/api/dashboard")
    assert data.status_code == 200
    assert data.json()["students"] == 60


def test_direct_write_and_delete_without_login(client):
    created = client.post("/api/students", json={
        "name": "Direct Student", "roll": "BSAIM-A-25-98",
        "section": "BSAI-A", "program": "BSAI"})
    assert created.status_code == 200
    sid = created.json()["id"]
    assert client.delete(f"/api/students/{sid}").status_code == 200


def test_dashboard_seed_counts(client):
    data = client.get("/api/dashboard", headers=auth(client)).json()
    assert data["students"] == 60
    assert data["rooms"] == 3 and data["seats_total"] == 68
    assert data["invigilators"] == 8
    assert data["relief_centers"] == 5 and data["villages"] == 10
    assert data["urgent_villages"][0]["urgency"] == 10
    assert isinstance(data["recent_activity"], list)


def test_student_crud_direct_access(client):
    admin = auth(client)
    viewer = auth(client, "viewer", "viewer123")
    operator = auth(client, "operator", "operator123")

    listed = client.get("/api/students?sort=name&page=1&page_size=5",
                        headers=viewer).json()
    assert listed["total"] == 60 and len(listed["items"]) == 5

    payload = {"name": "Test Student", "roll": "BSAIM-A-25-99",
               "section": "BSAI-A", "program": "BSAI"}
    assert client.post("/api/students", json={
        "name": "Viewer Student", "roll": "BSAIM-A-25-97",
        "section": "BSAI-A", "program": "BSAI"},
        headers=viewer).status_code == 200
    created = client.post("/api/students", json=payload, headers=operator)
    assert created.status_code == 200
    sid = created.json()["id"]
    assert client.post("/api/students", json=payload,
                       headers=operator).status_code == 400  # duplicate roll

    payload["name"] = "Renamed Student"
    updated = client.put(f"/api/students/{sid}", json=payload, headers=operator)
    assert updated.json()["name"] == "Renamed Student"

    assert client.delete(f"/api/students/{sid}",
                         headers=operator).status_code == 200


def test_rooms_invigilators_centers_villages_crud(client):
    admin = auth(client)
    room = client.post("/api/rooms", headers=admin, json={
        "name": "Lab 1", "capacity": 30, "rows": 5, "cols": 6,
        "building": "CS Block"})
    assert room.status_code == 200 and room.json()["name"] == "Lab 1"

    inv = client.post("/api/invigilators", headers=admin, json={
        "name": "Test Teacher", "department": "CS", "experience": 3})
    assert inv.status_code == 200

    center = client.post("/api/relief/centers", headers=admin, json={
        "name": "Test Center", "location": "Layyah", "food": 10,
        "water": 10, "medicine": 5, "tents": 2})
    assert center.status_code == 200

    village = client.post("/api/relief/villages", headers=admin, json={
        "name": "Basti Test", "population": 100, "urgency": 11})
    assert village.status_code == 422  # urgency must be 1-10
    village = client.post("/api/relief/villages", headers=admin, json={
        "name": "Basti Test", "population": 100, "urgency": 9,
        "food_needed": 10, "water_needed": 10, "medicine_needed": 2,
        "tents_needed": 1})
    assert village.status_code == 200

    for url in ("/api/rooms", "/api/invigilators",
                "/api/relief/centers", "/api/relief/villages"):
        body = client.get(url, headers=admin).json()
        assert "items" in body and "total" in body


def test_trie_search_and_inventory_reports(client):
    admin = auth(client)
    found = client.get("/api/search/students?q=Fouz", headers=admin).json()
    assert any(s["roll"] == "BSAIM-A-25-48" for s in found["items"])
    found = client.get("/api/search/students?q=BSAIM-A-25-4", headers=admin).json()
    assert found["items"]

    inv = client.get("/api/inventory", headers=admin).json()
    assert len(inv["centers"]) == 5 and "low_inventory" in inv

    summary = client.get("/api/reports/summary", headers=admin).json()
    assert summary["students"] == 60 and "relief" in summary
    assert summary["invigilator_leaderboard"][0]["experience"] == 14

    csv_res = client.get("/api/reports/seating.csv", headers=admin)
    assert csv_res.status_code == 200 and "roll" in csv_res.text
    csv_res = client.get("/api/reports/dispatches.csv", headers=admin)
    assert csv_res.status_code == 200 and "village" in csv_res.text
