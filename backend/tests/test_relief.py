import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.tests.test_api import auth


@pytest.fixture()
def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "relief.db")))


def test_graph_route_and_mst(client):
    admin = auth(client)
    graph = client.get("/api/relief/graph", headers=admin).json()
    assert len(graph["nodes"]) == 15
    assert len(graph["edges"]) == 28
    assert {n["type"] for n in graph["nodes"]} == {"center", "village"}

    route = client.get("/api/relief/route", headers=admin, params={
        "source": "Layyah City", "target": "Basti Ahmad Wala"}).json()
    assert route["path"] == ["Layyah City", "Basti Ahmad Wala"]
    assert route["distance"] == 9

    # Dijkstra prefers the shorter multi-hop road over a long direct one
    route = client.get("/api/relief/route", headers=admin, params={
        "source": "Chaubara", "target": "Fateh Pur"}).json()
    assert route["distance"] <= 38 + 28
    assert route["path"][0] == "Chaubara" and route["path"][-1] == "Fateh Pur"

    assert client.get("/api/relief/route", headers=admin, params={
        "source": "Nowhere", "target": "Layyah City"}).status_code == 404

    mst = client.get("/api/relief/mst", headers=admin).json()
    assert len(mst["edges"]) == 14
    assert mst["total_weight"] == sum(e["weight"] for e in mst["edges"])
    assert mst["total_weight"] < sum(e["weight"] for e in graph["edges"])


def test_dispatch_plan_priority_order(client):
    admin = auth(client)
    items = client.get("/api/relief/dispatch/plan", headers=admin).json()["items"]
    assert len(items) == 10
    urgencies = [i["urgency"] for i in items]
    assert urgencies == sorted(urgencies, reverse=True)
    assert items[0]["name"] == "Basti Ahmad Wala"
    assert items[0]["nearest_center"] == "Layyah City"
    assert items[0]["distance"] == 9


def test_dispatch_deducts_inventory_and_marks_served(client):
    admin = auth(client)
    villages = client.get("/api/relief/villages", headers=admin).json()["items"]
    village = next(v for v in villages if v["name"] == "Basti Ahmad Wala")
    centers_before = {c["name"]: c for c in
                      client.get("/api/inventory", headers=admin).json()["centers"]}

    res = client.post("/api/relief/dispatch", headers=admin,
                      json={"village_id": village["id"]})
    assert res.status_code == 200, res.text
    dispatch = res.json()
    assert dispatch["center_name"] == "Layyah City"
    assert dispatch["village_name"] == "Basti Ahmad Wala"
    assert dispatch["food"] == village["food_needed"]
    assert dispatch["distance"] == 9
    assert dispatch["path"] == ["Layyah City", "Basti Ahmad Wala"]
    assert dispatch["status"] == "dispatched"

    centers_after = {c["name"]: c for c in
                     client.get("/api/inventory", headers=admin).json()["centers"]}
    assert (centers_after["Layyah City"]["food"]
            == centers_before["Layyah City"]["food"] - dispatch["food"])

    served = client.get("/api/relief/villages", headers=admin).json()["items"]
    assert next(v for v in served if v["id"] == village["id"])["status"] == "served"

    again = client.post("/api/relief/dispatch", headers=admin,
                        json={"village_id": village["id"]})
    assert again.status_code == 400

    dispatches = client.get("/api/relief/dispatches", headers=admin).json()["items"]
    assert len(dispatches) == 1


def test_dispatch_no_stock_direct_access(client):
    admin = auth(client)
    viewer = auth(client, "viewer", "viewer123")
    village = client.post("/api/relief/villages", headers=admin, json={
        "name": "Basti Empty Test", "population": 50, "urgency": 5,
        "food_needed": 10, "water_needed": 0, "medicine_needed": 0,
        "tents_needed": 0}).json()
    center = client.post("/api/relief/centers", headers=admin, json={
        "name": "Empty Center", "location": "Layyah", "food": 0,
        "water": 0, "medicine": 0, "tents": 0}).json()

    # New points auto-connect to the hub; empty centres are rejected.
    res = client.post("/api/relief/dispatch", headers=admin, json={
        "village_id": village["id"], "center_id": center["id"]})
    assert res.status_code == 400
    assert client.post("/api/relief/dispatch", headers=viewer,
                       json={"village_id": village["id"]}).status_code == 200
    assert client.post("/api/relief/dispatch", headers=admin,
                       json={"village_id": 99999}).status_code == 404


def test_sqlite_connection_usable_across_threads(tmp_path):
    """Regression: FastAPI threadpool handoff caused Flood Relief 500s."""
    import threading

    from backend.database import get_connection, init_db

    db_path = str(tmp_path / "threads.db")
    init_db(db_path)
    conn = get_connection(db_path)
    errors = []

    def use_and_close():
        try:
            assert conn.execute("SELECT 1").fetchone()[0] == 1
            conn.close()
        except Exception as exc:  # pragma: no cover - failure detail
            errors.append(exc)

    worker = threading.Thread(target=use_and_close)
    worker.start()
    worker.join()
    assert errors == []


def test_new_relief_points_auto_connect_and_disconnected_is_graceful(tmp_path):
    import sqlite3

    db_path = str(tmp_path / "relief-fix.db")
    client = TestClient(create_app(db_path))
    admin = auth(client)

    village = client.post("/api/relief/villages", headers=admin, json={
        "name": "Basti New Road", "population": 100, "urgency": 5,
        "food_needed": 20, "water_needed": 25,
        "medicine_needed": 0, "tents_needed": 0})
    assert village.status_code == 200, village.text
    center = client.post("/api/relief/centers", headers=admin, json={
        "name": "New Relief Point", "location": "Layyah", "food": 50,
        "water": 50, "medicine": 10, "tents": 10})
    assert center.status_code == 200, center.text

    graph = client.get("/api/relief/graph", headers=admin)
    assert graph.status_code == 200
    assert graph.json()["connected"] is True
    assert graph.json()["isolated_nodes"] == []

    mst = client.get("/api/relief/mst", headers=admin)
    assert mst.status_code == 200
    assert mst.json()["connected"] is True
    assert len(mst.json()["edges"]) == mst.json()["node_count"] - 1

    route = client.get("/api/relief/route", headers=admin, params={
        "source": "New Relief Point", "target": "Basti New Road"})
    assert route.status_code == 200, route.text
    assert route.json()["path"][0] == "New Relief Point"
    assert route.json()["path"][-1] == "Basti New Road"

    # Disconnected point: graph/MST still respond; route returns 404.
    conn = sqlite3.connect(db_path)
    conn.execute("DELETE FROM road_edges WHERE source = ? OR target = ?",
                 ("Basti New Road", "Basti New Road"))
    conn.commit()
    conn.close()

    graph = client.get("/api/relief/graph", headers=admin)
    assert graph.status_code == 200
    assert graph.json()["isolated_nodes"] == ["Basti New Road"]
    mst = client.get("/api/relief/mst", headers=admin)
    assert mst.status_code == 200
    assert mst.json()["connected"] is False
    assert mst.json()["disconnected_nodes"] == ["Basti New Road"]
    route = client.get("/api/relief/route", headers=admin, params={
        "source": "Layyah City", "target": "Basti New Road"})
    assert route.status_code == 404


def test_concurrent_dispatch_never_drives_stock_negative(tmp_path):
    """Regression: concurrent dispatches from one centre both
    read the same stock and deducted, leaving medicine/tents negative.
    Dispatch must be a single write transaction."""
    import threading

    from backend.database import get_connection
    from backend.services import relief_engine

    db_path = str(tmp_path / "race.db")
    client = TestClient(create_app(db_path))
    admin = auth(client)
    center = client.post("/api/relief/centers", headers=admin, json={
        "name": "Race Center", "location": "Layyah", "food": 10,
        "water": 10, "medicine": 10, "tents": 10}).json()
    villages = [
        client.post("/api/relief/villages", headers=admin, json={
            "name": f"Race Village {i}", "population": 50, "urgency": 9,
            "food_needed": 8, "water_needed": 8,
            "medicine_needed": 8, "tents_needed": 8}).json()
        for i in range(4)
    ]

    results, errors = [], []

    def run(village_id):
        conn = get_connection(db_path)
        try:
            results.append(
                relief_engine.dispatch(conn, village_id, center["id"]))
        except Exception as exc:
            errors.append(exc)
        finally:
            conn.close()

    threads = [threading.Thread(target=run, args=(v["id"],))
               for v in villages]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    stock = next(c for c in
                 client.get("/api/inventory", headers=admin).json()["centers"]
                 if c["name"] == "Race Center")
    assert all(stock[item] >= 0
               for item in ("food", "water", "medicine", "tents"))
    assert sum(r["food"] for r in results) <= 10
    assert stock["food"] == 10 - sum(r["food"] for r in results)
