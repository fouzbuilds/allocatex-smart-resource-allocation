import pytest
from fastapi.testclient import TestClient

from backend.main import create_app

EXPECTED_SLUGS = [
    "array", "linked-list", "stack", "queue",
    "stack-queue-implementation", "circular-queue", "priority-queue",
    "infix-prefix-postfix", "tree-types", "binary-tree",
    "tree-traversal", "bst", "graph", "mst", "dijkstra",
    "dijkstra-mst", "hashing", "sorting", "searching",
]

# Sir's mandatory topics added after the first 14 (dijkstra-mst kept
# for compatibility; array/linked-list/sorting/searching are extras).
NEW_SLUGS = [
    "stack-queue-implementation", "tree-types", "binary-tree",
    "infix-prefix-postfix", "mst", "dijkstra",
]


@pytest.fixture()
def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "test.db")))


def auth(client, username=None, password=None):
    """Direct access: no login, no headers needed."""
    return {}


def save(client, headers, topic="stack", operations=3, state=None):
    res = client.post("/api/visualizer/sessions", headers=headers, json={
        "topic": topic, "operations": operations,
        "state": state if state is not None else {"items": [1, 2, 3]}})
    assert res.status_code == 200, res.text
    return res.json()


def test_direct_access_on_all_endpoints(client):
    assert client.get("/api/visualizer/topics").status_code == 200
    assert client.get("/api/visualizer/complexity").status_code == 200
    assert client.get("/api/visualizer/complexity?topic=bst").status_code == 200
    assert client.get("/api/visualizer/sessions").status_code == 200
    assert client.get("/api/visualizer/progress").status_code == 200
    assert client.post("/api/visualizer/sessions",
                       json={"topic": "stack"}).status_code == 200


def test_topics_catalogue_has_19_topics(client):
    body = client.get("/api/visualizer/topics", headers=auth(client)).json()
    assert body["total"] == 19
    assert [t["slug"] for t in body["items"]] == EXPECTED_SLUGS
    assert "avl" not in [t["slug"] for t in body["items"]]
    assert "recursion" not in [t["slug"] for t in body["items"]]
    for topic in body["items"]:
        assert topic["title"] and topic["category"] and topic["description"]
        assert topic["operations"], topic["slug"]
        assert topic["complexity"], topic["slug"]
        for row in topic["complexity"]:
            assert set(row) == {"operation", "average", "worst", "space"}


def test_complexity_all_one_and_invalid(client):
    headers = auth(client)

    all_body = client.get("/api/visualizer/complexity", headers=headers).json()
    assert all_body["total"] == 19
    assert [e["topic"] for e in all_body["items"]] == EXPECTED_SLUGS
    assert "avl" not in [e["topic"] for e in all_body["items"]]
    assert "recursion" not in [e["topic"] for e in all_body["items"]]
    assert all(e["rows"] for e in all_body["items"])

    one = client.get("/api/visualizer/complexity?topic=bst",
                     headers=headers).json()
    assert one["topic"] == "bst" and one["title"]
    search_row = next(r for r in one["rows"] if r["operation"] == "Search")
    assert search_row["average"] == "O(log n)"
    assert search_row["worst"] == "O(n)"

    missing = client.get("/api/visualizer/complexity?topic=trie",
                         headers=headers)
    assert missing.status_code == 404


def test_new_sir_topics_complexity_and_session_save(client):
    headers = auth(client)
    for slug in NEW_SLUGS:
        one = client.get(f"/api/visualizer/complexity?topic={slug}",
                         headers=headers)
        assert one.status_code == 200, slug
        assert one.json()["topic"] == slug and one.json()["rows"]
        # schema Literal accepts the new slug for a saved session
        assert save(client, headers, topic=slug)["topic"] == slug
    progress = client.get("/api/visualizer/progress",
                          headers=headers).json()
    assert progress["total_topics"] == 19
    assert progress["topics_practiced"] == len(NEW_SLUGS)


def test_save_and_list_sessions_direct_access(client):
    viewer = auth(client, "viewer", "viewer123")  # viewer may practise
    operator = auth(client, "operator", "operator123")

    saved = save(client, viewer, topic="bst", operations=5,
                 state={"root": 10, "values": [10, 5, 15]})
    assert saved["topic"] == "bst" and saved["operations"] == 5
    assert saved["state"] == {"root": 10, "values": [10, 5, 15]}
    assert saved["id"] and saved["user_id"] and saved["created_at"]
    save(client, viewer, topic="stack", operations=2)
    save(client, operator, topic="queue", operations=7)

    listed = client.get("/api/visualizer/sessions").json()
    assert listed["total"] == 3
    # newest first, all in the shared direct-access demo context
    assert [s["topic"] for s in listed["items"]] == ["queue", "stack", "bst"]
    assert all(s["user_id"] == saved["user_id"] for s in listed["items"])

    limited = client.get("/api/visualizer/sessions?limit=1").json()
    assert limited["total"] == 1
    assert limited["items"][0]["topic"] == "queue"


def test_progress_summary_per_topic(client):
    viewer = auth(client, "viewer", "viewer123")
    operator = auth(client, "operator", "operator123")

    empty = client.get("/api/visualizer/progress", headers=viewer).json()
    assert empty["total_topics"] == 19
    assert empty["topics_practiced"] == 0
    assert empty["total_sessions"] == 0 and empty["total_operations"] == 0
    assert len(empty["items"]) == 19

    save(client, viewer, topic="bst", operations=5)
    save(client, viewer, topic="bst", operations=4)
    save(client, viewer, topic="sorting", operations=6)
    save(client, operator, topic="bst", operations=99)  # shared demo context

    progress = client.get("/api/visualizer/progress", headers=viewer).json()
    assert progress["topics_practiced"] == 2
    assert progress["total_sessions"] == 4
    assert progress["total_operations"] == 114
    by_topic = {i["topic"]: i for i in progress["items"]}
    assert by_topic["bst"]["sessions"] == 3
    assert by_topic["bst"]["operations"] == 108
    assert by_topic["bst"]["last_practiced"]
    assert by_topic["sorting"]["sessions"] == 1
    assert by_topic["graph"]["sessions"] == 0
    assert by_topic["graph"]["operations"] == 0
    assert by_topic["graph"]["last_practiced"] is None
    assert "avl" not in by_topic
    assert "recursion" not in by_topic


def test_invalid_topic_and_negative_operations_rejected(client):
    headers = auth(client)
    bad_topic = client.post("/api/visualizer/sessions", headers=headers,
                            json={"topic": "trie", "operations": 1})
    assert bad_topic.status_code == 422
    for removed in ("avl", "recursion"):
        res = client.post("/api/visualizer/sessions", headers=headers,
                          json={"topic": removed, "operations": 1})
        assert res.status_code == 422, removed
    negative = client.post("/api/visualizer/sessions", headers=headers,
                           json={"topic": "stack", "operations": -1})
    assert negative.status_code == 422
    # defaults: operations/state optional
    minimal = client.post("/api/visualizer/sessions", headers=headers,
                          json={"topic": "hashing"})
    assert minimal.status_code == 200
    assert minimal.json()["operations"] == 0
    assert minimal.json()["state"] == {}
