"""Dijkstra shortest path over a Graph, using our own PriorityQueue."""

from .priority_queue import PriorityQueue


def dijkstra(graph, source, target):
    """Return (path_list, distance) or (None, None) if unreachable."""
    if not graph.has_node(source) or not graph.has_node(target):
        return None, None
    dist = {source: 0}
    prev = {}
    visited = set()
    pq = PriorityQueue()
    pq.push(source, 0)  # priority = -distance so smallest distance pops first
    while not pq.is_empty():
        node = pq.pop()
        if node in visited:
            continue
        visited.add(node)
        if node == target:
            break
        for nbr, weight in graph.neighbours(node):
            nd = dist[node] + weight
            if nbr not in dist or nd < dist[nbr]:
                dist[nbr] = nd
                prev[nbr] = node
                pq.push(nbr, -nd)
    if target not in dist:
        return None, None
    path, cur = [target], target
    while cur != source:
        cur = prev[cur]
        path.append(cur)
    path.reverse()
    return path, dist[target]


def all_distances(graph, source):
    """Shortest distance from source to every reachable node."""
    if not graph.has_node(source):
        return {}
    dist = {source: 0}
    visited = set()
    pq = PriorityQueue()
    pq.push(source, 0)
    while not pq.is_empty():
        node = pq.pop()
        if node in visited:
            continue
        visited.add(node)
        for nbr, weight in graph.neighbours(node):
            nd = dist[node] + weight
            if nbr not in dist or nd < dist[nbr]:
                dist[nbr] = nd
                pq.push(nbr, -nd)
    return dist
