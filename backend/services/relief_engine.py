"""Flood relief engine for Layyah.

Road network = Graph; routes = Dijkstra; cheapest network = Kruskal MST;
dispatch order = PriorityQueue (urgency desc, population tie-break);
dispatch jobs pass through a FIFO Queue before processing.
"""

from fastapi import HTTPException

from ..database import rows_to_dicts
from ..datastructures import Graph, PriorityQueue, Queue, dijkstra, kruskal_mst
from ..models.dispatch import all_dispatches, get_dispatch
from ..models.relief_center import ITEMS, ReliefCenterRepo
from ..models.village import VillageRepo

HUB_CENTER = "Layyah City"
# Default road distance for a point with no surveyed road yet.
DEFAULT_ROAD_KM = {"center": 20, "village": 15}


def _node_names(conn):
    centers = ReliefCenterRepo.all(conn)
    villages = VillageRepo.all(conn)
    return centers, villages


def _valid_edges(conn, known_names):
    """Road edges whose endpoints still exist, with a usable weight.

    Stale edges (renamed/deleted points, bad weights) are ignored rather
    than creating phantom graph nodes or crashing MST/route requests.
    """
    edges = []
    for edge in rows_to_dicts(conn.execute("SELECT * FROM road_edges ORDER BY id")):
        if edge["source"] not in known_names or edge["target"] not in known_names:
            continue
        if edge["source"] == edge["target"]:
            continue
        try:
            weight = float(edge["weight"])
        except (TypeError, ValueError):
            continue
        if weight <= 0:
            continue
        edges.append({"source": edge["source"], "target": edge["target"],
                      "weight": weight})
    return edges


def build_graph(conn):
    centers, villages = _node_names(conn)
    graph = Graph()
    for center in centers:
        graph.add_node(center["name"])
    for village in villages:
        graph.add_node(village["name"])
    for edge in _valid_edges(conn, set(graph.nodes())):
        graph.add_edge(edge["source"], edge["target"], edge["weight"])
    return graph


def _components(graph):
    seen, components = set(), []
    for node in graph.nodes():
        if node in seen:
            continue
        stack, component = [node], []
        seen.add(node)
        while stack:
            current = stack.pop()
            component.append(current)
            for neighbour, _weight in graph.neighbours(current):
                if neighbour not in seen:
                    seen.add(neighbour)
                    stack.append(neighbour)
        components.append(component)
    return components


def _disconnected_nodes(graph):
    if len(graph.nodes()) <= 1:
        return []
    components = _components(graph)
    if len(components) <= 1:
        return []
    main = max(components, key=len)
    return sorted(node for node in graph.nodes() if node not in main)


def connect_new_node(conn, name, kind):
    """Connect a newly added centre/village to the hub centre."""
    if not name or name == HUB_CENTER:
        return False
    centers, villages = _node_names(conn)
    known = {c["name"] for c in centers} | {v["name"] for v in villages}
    if name not in known or HUB_CENTER not in known:
        return False
    graph = build_graph(conn)
    if graph.degree(name) > 0:
        return False
    conn.execute(
        "INSERT INTO road_edges (source, target, weight) VALUES (?, ?, ?)",
        (name, HUB_CENTER, DEFAULT_ROAD_KM.get(kind, 15)))
    conn.commit()
    return True


def ensure_road_connectivity(conn):
    """Repair points added before auto-connect existed (startup migration)."""
    centers, villages = _node_names(conn)
    changed = False
    for center in centers:
        changed = connect_new_node(conn, center["name"], "center") or changed
    for village in villages:
        changed = connect_new_node(conn, village["name"], "village") or changed
    return changed


def rename_road_node(conn, old_name, new_name):
    if old_name and new_name and old_name != new_name:
        conn.execute("UPDATE road_edges SET source = ? WHERE source = ?",
                     (new_name, old_name))
        conn.execute("UPDATE road_edges SET target = ? WHERE target = ?",
                     (new_name, old_name))
        conn.commit()


def remove_road_node(conn, name):
    if name:
        conn.execute("DELETE FROM road_edges WHERE source = ? OR target = ?",
                     (name, name))
        conn.commit()


def graph_payload(conn):
    centers, villages = _node_names(conn)
    graph = build_graph(conn)
    disconnected = _disconnected_nodes(graph)
    nodes = ([{"name": c["name"], "type": "center",
               "connected": graph.degree(c["name"]) > 0} for c in centers] +
             [{"name": v["name"], "type": "village",
               "connected": graph.degree(v["name"]) > 0} for v in villages])
    edges = _valid_edges(conn, set(graph.nodes()))
    return {"nodes": nodes, "edges": edges,
            "connected": not disconnected,
            "isolated_nodes": disconnected,
            "disconnected_nodes": disconnected}


def route(conn, source, target):
    graph = build_graph(conn)
    if not graph.has_node(source):
        raise HTTPException(404, f"Source not found: {source}")
    if not graph.has_node(target):
        raise HTTPException(404, f"Village not found: {target}")
    if source == target:
        return {"source": source, "target": target, "path": [source],
                "distance": 0}
    path, distance = dijkstra(graph, source, target)
    if path is None:
        raise HTTPException(
            404, f"No road route from {source} to {target} yet. "
                 "This location is disconnected from the road network.")
    return {"source": source, "target": target, "path": path, "distance": distance}


def mst(conn):
    graph = build_graph(conn)
    edges, total = kruskal_mst(graph)
    disconnected = _disconnected_nodes(graph)
    return {"edges": [{"source": u, "target": v, "weight": w} for u, v, w in edges],
            "total_weight": total,
            "node_count": len(graph.nodes()),
            "connected": not disconnected,
            "component_count": len(_components(graph)) if graph.nodes() else 0,
            "disconnected_nodes": disconnected}


def nearest_center(conn, village, graph=None):
    """Closest center (Dijkstra) that still has any stock."""
    graph = graph or build_graph(conn)
    best = None
    for center in ReliefCenterRepo.all(conn):
        if not any(center[item] > 0 for item in ITEMS):
            continue
        path, distance = dijkstra(graph, center["name"], village["name"])
        if path is not None and (best is None or distance < best[2]):
            best = (center, path, distance)
    return best


def dispatch_plan(conn):
    graph = build_graph(conn)
    pq = PriorityQueue()
    for village in VillageRepo.all(conn):
        if village["status"] != "served":
            pq.push(village, village["urgency"] * 100000 + village["population"])
    items = []
    for village in pq.drain():
        found = nearest_center(conn, village, graph)
        item = dict(village)
        item["nearest_center"] = found[0]["name"] if found else None
        item["distance"] = found[2] if found else None
        items.append(item)
    return {"items": items}


def urgent_villages(conn, limit=5):
    pq = PriorityQueue()
    for village in VillageRepo.all(conn):
        if village["status"] != "served":
            pq.push(village, village["urgency"] * 100000 + village["population"])
    return pq.drain()[:limit]


def dispatch(conn, village_id, center_id=None):
    # Single write transaction: prevents concurrent dispatches from
    # overselling stock. BEGIN IMMEDIATE locks before stock is read.
    own_txn = not conn.in_transaction
    if own_txn:
        conn.execute("BEGIN IMMEDIATE")
    try:
        village = VillageRepo.get(conn, village_id)
        if village is None:
            raise HTTPException(404, "Village not found")
        if village["status"] == "served":
            raise HTTPException(400, "Village already served")

        jobs = Queue()
        jobs.enqueue({"village_id": village_id, "center_id": center_id})
        job = jobs.dequeue()

        graph = build_graph(conn)
        if job["center_id"] is not None:
            center = ReliefCenterRepo.get(conn, job["center_id"])
            if center is None:
                raise HTTPException(404, "Relief center not found")
            path, distance = dijkstra(graph, center["name"], village["name"])
            if path is None:
                raise HTTPException(400, "No road route from center to village")
        else:
            found = nearest_center(conn, village, graph)
            if found is None:
                raise HTTPException(400, "No relief center has stock available")
            center, path, distance = found

        amounts = {item: min(village[f"{item}_needed"], center[item])
                   for item in ITEMS}
        if sum(amounts.values()) == 0:
            raise HTTPException(400, "No stock available at selected center")

        # Guarded deduction: stock must never go below zero.
        cur = conn.execute(
            "UPDATE relief_centers SET food = food - ?, water = water - ?, "
            "medicine = medicine - ?, tents = tents - ? WHERE id = ? "
            "AND food >= ? AND water >= ? AND medicine >= ? AND tents >= ?",
            (amounts["food"], amounts["water"], amounts["medicine"],
             amounts["tents"], center["id"], amounts["food"],
             amounts["water"], amounts["medicine"], amounts["tents"]))
        if cur.rowcount != 1:
            raise HTTPException(400, "No stock available at selected center")
        cur = conn.execute(
            "UPDATE villages SET status = 'served' "
            "WHERE id = ? AND status != 'served'", (village["id"],))
        if cur.rowcount != 1:
            raise HTTPException(400, "Village already served")
        cur = conn.execute(
            "INSERT INTO dispatches (village_id, center_id, village_name, "
            "center_name, food, water, medicine, tents, distance, path, "
            "status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'dispatched')",
            (village["id"], center["id"], village["name"], center["name"],
             amounts["food"], amounts["water"], amounts["medicine"],
             amounts["tents"], distance, " > ".join(path)))
        dispatch_id = cur.lastrowid
        conn.execute(
            "INSERT INTO activity_log (action, detail) VALUES (?, ?)",
            ("dispatch",
             f"{center['name']} -> {village['name']} ({distance} km): "
             f"food {amounts['food']}, water {amounts['water']}, "
             f"medicine {amounts['medicine']}, tents {amounts['tents']}"))
        if own_txn:
            conn.commit()
    except BaseException:
        if own_txn:
            conn.rollback()
        raise
    return get_dispatch(conn, dispatch_id)


def list_dispatches(conn):
    return {"items": all_dispatches(conn)}
