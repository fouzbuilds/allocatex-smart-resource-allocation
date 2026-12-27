"""Data-structure visualizer: topic catalogue, complexity tables and
per-user practice-session persistence / progress.

The catalogue is static metadata the frontend renders from; sessions are
the only stored state (see models/visualizer_session.py).
"""

import copy

from ..models.visualizer_session import VisualizerSessionRepo


def _row(operation, average, worst, space):
    return {"operation": operation, "average": average,
            "worst": worst, "space": space}


TOPICS = [
    {
        "slug": "array",
        "title": "Array",
        "category": "Linear Structures",
        "description": "Fixed-size contiguous storage with O(1) index "
                       "access; inserting or deleting in the middle "
                       "shifts elements.",
        "operations": ["access", "search", "insert", "delete", "update"],
        "complexity": [
            _row("Access by index", "O(1)", "O(1)", "O(1)"),
            _row("Search", "O(n)", "O(n)", "O(1)"),
            _row("Insert / delete at end", "O(1)", "O(1)", "O(1)"),
            _row("Insert / delete in middle", "O(n)", "O(n)", "O(1)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "linked-list",
        "title": "Linked List",
        "category": "Linear Structures",
        "description": "Nodes linked by pointers; cheap insert/delete at "
                       "a known node, but access means walking the chain.",
        "operations": ["insert-head", "insert-tail", "delete",
                       "search", "traverse", "reverse"],
        "complexity": [
            _row("Access / search", "O(n)", "O(n)", "O(1)"),
            _row("Insert / delete at head", "O(1)", "O(1)", "O(1)"),
            _row("Insert at tail (tail pointer)", "O(1)", "O(1)", "O(1)"),
            _row("Delete tail (singly linked)", "O(n)", "O(n)", "O(1)"),
            _row("Insert / delete at known node", "O(1)", "O(1)", "O(1)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "stack",
        "title": "Stack",
        "category": "Stacks & Queues",
        "description": "Last-in, first-out (LIFO): push and pop happen "
                       "only at the top. Used for undo, recursion and "
                       "expression evaluation.",
        "operations": ["push", "pop", "peek", "is-empty"],
        "complexity": [
            _row("Push", "O(1)", "O(1)", "O(1)"),
            _row("Pop", "O(1)", "O(1)", "O(1)"),
            _row("Peek", "O(1)", "O(1)", "O(1)"),
            _row("Search", "O(n)", "O(n)", "O(1)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "queue",
        "title": "Queue",
        "category": "Stacks & Queues",
        "description": "First-in, first-out (FIFO): enqueue at the rear, "
                       "dequeue from the front. Used for scheduling "
                       "and breadth-first search.",
        "operations": ["enqueue", "dequeue", "front", "is-empty"],
        "complexity": [
            _row("Enqueue", "O(1)", "O(1)", "O(1)"),
            _row("Dequeue", "O(1)", "O(1)", "O(1)"),
            _row("Front / peek", "O(1)", "O(1)", "O(1)"),
            _row("Search", "O(n)", "O(n)", "O(1)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "stack-queue-implementation",
        "title": "Stack & Queue Implementation",
        "category": "Stacks & Queues",
        "description": "Implementing a stack and a queue with an array "
                       "or a linked list. Arrays are contiguous (fixed "
                       "size, or resizing); linked lists grow node by "
                       "node. A queue needs front/rear pointers (or a "
                       "circular array) so dequeue never shifts.",
        "operations": ["stack-with-array", "stack-with-linked-list",
                       "queue-with-array", "queue-with-linked-list"],
        "complexity": [
            _row("Push / pop (array stack)", "O(1)", "O(n)", "O(1)"),
            _row("Push / pop (linked-list stack)", "O(1)", "O(1)", "O(1)"),
            _row("Enqueue / dequeue (circular array queue)",
                 "O(1)", "O(1)", "O(1)"),
            _row("Enqueue / dequeue (linked-list queue, front + rear)",
                 "O(1)", "O(1)", "O(1)"),
            _row("Dequeue (array queue with shifting)",
                 "O(n)", "O(n)", "O(1)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "circular-queue",
        "title": "Circular Queue",
        "category": "Stacks & Queues",
        "description": "A queue over a fixed array where front/rear wrap "
                       "around with modulo arithmetic, reusing freed "
                       "slots instead of shifting.",
        "operations": ["enqueue", "dequeue", "front", "is-full",
                       "is-empty"],
        "complexity": [
            _row("Enqueue", "O(1)", "O(1)", "O(1)"),
            _row("Dequeue", "O(1)", "O(1)", "O(1)"),
            _row("Front / peek", "O(1)", "O(1)", "O(1)"),
            _row("Search", "O(n)", "O(n)", "O(1)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "priority-queue",
        "title": "Priority Queue",
        "category": "Stacks & Queues",
        "description": "Elements leave by priority, not arrival order. "
                       "Backed by a binary heap: peek is O(1), insert "
                       "and extract are O(log n). Equal priorities "
                       "leave in FIFO arrival order.",
        "operations": ["insert", "extract-min", "peek", "build-heap"],
        "complexity": [
            _row("Insert", "O(log n)", "O(log n)", "O(1)"),
            _row("Extract min / max", "O(log n)", "O(log n)", "O(1)"),
            _row("Peek", "O(1)", "O(1)", "O(1)"),
            _row("Search", "O(n)", "O(n)", "O(1)"),
            _row("Build heap", "O(n)", "O(n)", "O(1)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "infix-prefix-postfix",
        "title": "Infix, Prefix & Postfix",
        "category": "Stacks & Queues",
        "description": "Where the operator sits: infix between operands "
                       "(A + B, needs precedence and parentheses), "
                       "prefix before (+ A B) and postfix after "
                       "(A B +). Conversion and evaluation use a "
                       "stack: postfix is scanned left to right, "
                       "prefix right to left.",
        "operations": ["infix-to-postfix", "infix-to-prefix",
                       "evaluate-postfix", "evaluate-prefix"],
        "complexity": [
            _row("Infix to postfix / prefix conversion",
                 "O(n)", "O(n)", "O(n)"),
            _row("Evaluate postfix (left to right)",
                 "O(n)", "O(n)", "O(n)"),
            _row("Evaluate prefix (right to left)",
                 "O(n)", "O(n)", "O(n)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "tree-types",
        "title": "Tree & Types of Tree",
        "category": "Trees",
        "description": "A tree is a hierarchy: one root, parent/child "
                       "links, leaves with no children, height and "
                       "depth per node. Types include general, binary, "
                       "full (0 or 2 children), complete (filled left "
                       "to right), perfect (all leaves at one level), "
                       "balanced, BST, AVL and skewed (degenerate).",
        "operations": ["general-tree", "full-binary-tree",
                       "complete-binary-tree", "perfect-binary-tree",
                       "balanced-tree", "skewed-tree"],
        "complexity": [
            _row("Traversal (any tree)", "O(n)", "O(n)", "O(h)"),
            _row("Search (general / binary tree)", "O(n)", "O(n)", "O(h)"),
            _row("Search (balanced BST / AVL)",
                 "O(log n)", "O(log n)", "O(1)"),
            _row("Height (balanced tree)", "O(log n)", "O(log n)", "O(1)"),
            _row("Height (skewed tree)", "O(n)", "O(n)", "O(1)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "binary-tree",
        "title": "Binary Tree",
        "category": "Trees",
        "description": "Every node has at most two children, left and "
                       "right, with no ordering rule (that is what "
                       "makes a BST different). A level with depth d "
                       "holds at most 2^d nodes; height decides how "
                       "fast operations can be.",
        "operations": ["insert", "delete", "search", "traverse",
                       "height"],
        "complexity": [
            _row("Search", "O(n)", "O(n)", "O(h)"),
            _row("Insert (level-order, first empty slot)",
                 "O(n)", "O(n)", "O(w)"),
            _row("Delete", "O(n)", "O(n)", "O(h)"),
            _row("Traversal", "O(n)", "O(n)", "O(h)"),
            _row("Height", "O(n)", "O(n)", "O(h)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "tree-traversal",
        "title": "Tree Traversal",
        "category": "Trees",
        "description": "Visiting every node exactly once: inorder, "
                       "preorder and postorder are depth-first; "
                       "level-order is breadth-first (queue-based).",
        "operations": ["inorder", "preorder", "postorder", "level-order"],
        "complexity": [
            _row("Inorder / preorder / postorder", "O(n)", "O(n)", "O(h)"),
            _row("Level-order (BFS)", "O(n)", "O(n)", "O(w)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "bst",
        "title": "Binary Search Tree (BST)",
        "category": "Trees",
        "description": "Left subtree < root < right subtree. Balanced "
                       "shape gives O(log n); sorted insertions "
                       "degenerate it into a linked list, O(n).",
        "operations": ["insert", "search", "delete", "inorder"],
        "complexity": [
            _row("Search", "O(log n)", "O(n)", "O(1)"),
            _row("Insert", "O(log n)", "O(n)", "O(1)"),
            _row("Delete", "O(log n)", "O(n)", "O(1)"),
            _row("Traversal", "O(n)", "O(n)", "O(h)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "graph",
        "title": "Graph (BFS / DFS)",
        "category": "Graphs",
        "description": "Vertices joined by edges (adjacency list). BFS "
                       "explores level by level with a queue; DFS goes "
                       "deep first with a stack / recursion.",
        "operations": ["add-vertex", "add-edge", "bfs", "dfs"],
        "complexity": [
            _row("BFS / DFS", "O(V + E)", "O(V + E)", "O(V)"),
            _row("Add vertex", "O(1)", "O(1)", "O(1)"),
            _row("Add edge (adjacency list)", "O(1)", "O(1)", "O(1)"),
            _row("Check edge (adjacency list)", "O(degree)", "O(V)", "O(1)"),
            _row("Storage (adjacency list)", "-", "-", "O(V + E)"),
        ],
    },
    {
        "slug": "mst",
        "title": "Minimum Spanning Tree (MST)",
        "category": "Graphs",
        "description": "Connects every vertex with minimum total edge "
                       "weight: exactly V - 1 edges and no cycles. "
                       "Prim grows one tree from a start vertex with "
                       "a priority queue; Kruskal sorts all edges "
                       "and adds each one that forms no cycle "
                       "(union-find).",
        "operations": ["prim", "kruskal"],
        "complexity": [
            _row("Prim (binary heap)", "O((V + E) log V)",
                 "O((V + E) log V)", "O(V)"),
            _row("Kruskal", "O(E log E)", "O(E log E)", "O(V)"),
            _row("Union-find operation", "O(alpha(V))", "O(alpha(V))",
                 "O(1)"),
            _row("Storage", "-", "-", "O(V + E)"),
        ],
    },
    {
        "slug": "dijkstra",
        "title": "Dijkstra's Algorithm",
        "category": "Graphs",
        "description": "Single-source shortest paths in a weighted "
                       "graph with non-negative weights only. A "
                       "priority queue repeatedly extracts the "
                       "closest unsettled vertex and relaxes its "
                       "edges: dist[v] = min(dist[v], dist[u] + w).",
        "operations": ["dijkstra", "relax-edge"],
        "complexity": [
            _row("Dijkstra (binary heap)", "O((V + E) log V)",
                 "O((V + E) log V)", "O(V)"),
            _row("Dijkstra (simple array)", "O(V^2)", "O(V^2)", "O(V)"),
            _row("Relax edge (heap update)", "O(log V)", "O(log V)",
                 "O(1)"),
            _row("Storage", "-", "-", "O(V + E)"),
        ],
    },
    {
        "slug": "dijkstra-mst",
        "title": "Dijkstra & MST",
        "category": "Graphs",
        "description": "Dijkstra finds shortest paths from one source "
                       "(non-negative weights, priority queue); Prim "
                       "and Kruskal build a minimum spanning tree.",
        "operations": ["dijkstra", "prim", "kruskal"],
        "complexity": [
            _row("Dijkstra (binary heap)", "O((V + E) log V)",
                 "O((V + E) log V)", "O(V)"),
            _row("Prim (binary heap)", "O((V + E) log V)",
                 "O((V + E) log V)", "O(V)"),
            _row("Kruskal", "O(E log E)", "O(E log E)", "O(V)"),
            _row("Storage", "-", "-", "O(V + E)"),
        ],
    },
    {
        "slug": "hashing",
        "title": "Hashing",
        "category": "Hashing",
        "description": "A hash function maps keys to table slots; "
                       "collisions are resolved by chaining or open "
                       "addressing (linear probing). Good hashing "
                       "keeps operations near O(1).",
        "operations": ["insert", "search", "delete"],
        "complexity": [
            _row("Insert", "O(1)", "O(n)", "O(1)"),
            _row("Search", "O(1)", "O(n)", "O(1)"),
            _row("Delete", "O(1)", "O(n)", "O(1)"),
            _row("Storage", "-", "-", "O(n)"),
        ],
    },
    {
        "slug": "sorting",
        "title": "Sorting",
        "category": "Algorithms",
        "description": "Ordering elements by comparison: simple "
                       "quadratic sorts vs divide-and-conquer merge / "
                       "quick sort and heap sort at O(n log n).",
        "operations": ["bubble-sort", "selection-sort", "insertion-sort",
                       "merge-sort", "quick-sort", "heap-sort"],
        "complexity": [
            _row("Bubble sort", "O(n^2)", "O(n^2)", "O(1)"),
            _row("Selection sort", "O(n^2)", "O(n^2)", "O(1)"),
            _row("Insertion sort", "O(n^2)", "O(n^2)", "O(1)"),
            _row("Merge sort", "O(n log n)", "O(n log n)", "O(n)"),
            _row("Quick sort", "O(n log n)", "O(n^2)", "O(log n)"),
            _row("Heap sort", "O(n log n)", "O(n log n)", "O(1)"),
        ],
    },
    {
        "slug": "searching",
        "title": "Searching",
        "category": "Algorithms",
        "description": "Finding a target value: linear search scans "
                       "everything; binary search halves a sorted "
                       "array each step for O(log n).",
        "operations": ["linear-search", "binary-search", "jump-search"],
        "complexity": [
            _row("Linear search", "O(n)", "O(n)", "O(1)"),
            _row("Binary search (sorted data)", "O(log n)", "O(log n)",
                 "O(1)"),
            _row("Jump search (sorted data)", "O(sqrt(n))", "O(sqrt(n))",
                 "O(1)"),
        ],
    },
]

TOPIC_SLUGS = [t["slug"] for t in TOPICS]
_BY_SLUG = {t["slug"]: t for t in TOPICS}


def list_topics():
    """All 19 topics with metadata + complexity rows (deep copy)."""
    return copy.deepcopy(TOPICS)


def get_topic(topic):
    """One topic dict, or None if the slug is unknown."""
    found = _BY_SLUG.get(topic)
    return copy.deepcopy(found) if found else None


def get_complexity(topic=None):
    """Complexity table(s).

    No topic -> one entry per topic. With a topic -> that topic's entry.
    Raises KeyError for an unknown slug (router maps it to 404).
    """
    if topic is None:
        return [{"topic": t["slug"], "title": t["title"],
                 "rows": copy.deepcopy(t["complexity"])} for t in TOPICS]
    found = _BY_SLUG.get(topic)
    if found is None:
        raise KeyError(topic)
    return {"topic": found["slug"], "title": found["title"],
            "rows": copy.deepcopy(found["complexity"])}


def save_session(conn, user, payload):
    """Persist one practice session for `user` (any role may practise)."""
    return VisualizerSessionRepo.create_for_user(
        conn, user["id"], payload["topic"],
        payload.get("operations", 0), payload.get("state") or {})


def list_sessions(conn, user, limit=20):
    """The user's own saved sessions, newest first."""
    limit = max(1, min(int(limit), 100))
    return VisualizerSessionRepo.list_for_user(conn, user["id"], limit)


def progress_summary(conn, user):
    """Per-topic practice totals for `user`, all 19 topics included
    (unpractised topics report zeros) plus grand totals."""
    practised = {r["topic"]: r
                 for r in VisualizerSessionRepo.progress_rows(conn, user["id"])}
    items = []
    for t in TOPICS:
        row = practised.get(t["slug"], {})
        items.append({
            "topic": t["slug"],
            "title": t["title"],
            "category": t["category"],
            "sessions": row.get("sessions", 0),
            "operations": row.get("operations", 0),
            "last_practiced": row.get("last_practiced"),
        })
    return {
        "items": items,
        "total_topics": len(TOPICS),
        "topics_practiced": sum(1 for i in items if i["sessions"] > 0),
        "total_sessions": sum(i["sessions"] for i in items),
        "total_operations": sum(i["operations"] for i in items),
    }
