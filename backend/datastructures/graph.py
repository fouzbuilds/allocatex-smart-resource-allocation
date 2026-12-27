"""Weighted undirected Graph with adjacency lists.

Used for the Layyah road network and for seat-adjacency clash checking.
"""


class Graph:
    def __init__(self):
        self.adjacency = {}  # node -> list[(neighbour, weight)]

    def add_node(self, node):
        self.adjacency.setdefault(node, [])

    def add_edge(self, u, v, weight=1):
        self.add_node(u)
        self.add_node(v)
        self.adjacency[u].append((v, weight))
        self.adjacency[v].append((u, weight))

    def neighbours(self, node):
        return list(self.adjacency.get(node, []))

    def nodes(self):
        return list(self.adjacency.keys())

    def edges(self):
        seen, out = set(), []
        for u, nbrs in self.adjacency.items():
            for v, w in nbrs:
                key = tuple(sorted((str(u), str(v))))
                if key not in seen:
                    seen.add(key)
                    out.append((u, v, w))
        return out

    def has_node(self, node):
        return node in self.adjacency

    def degree(self, node):
        return len(self.adjacency.get(node, []))
