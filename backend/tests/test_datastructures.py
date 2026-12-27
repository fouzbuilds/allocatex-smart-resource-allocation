from backend.datastructures import (BST, Graph, HashMap, PriorityQueue, Queue,
                                    Stack, Trie, bubble_sort, dijkstra,
                                    kruskal_mst, merge_sort, quick_sort)


def test_hash_map_put_get_remove_resize():
    hm = HashMap(capacity=8)
    for i in range(100):
        hm.put(f"roll-{i}", i)
    assert len(hm) == 100
    assert hm.get("roll-42") == 42
    assert hm.get("missing") is None
    hm.put("roll-42", 999)
    assert hm.get("roll-42") == 999 and len(hm) == 100
    assert 0 <= hm.bucket_index("roll-42") < hm.capacity
    assert hm.remove("roll-42") and hm.get("roll-42") is None


def test_queue_fifo_and_growth():
    q = Queue(capacity=4)
    for i in range(20):
        q.enqueue(i)
    assert q.peek() == 0
    assert [q.dequeue() for _ in range(20)] == list(range(20))
    assert q.is_empty() and q.dequeue() is None


def test_priority_queue_highest_first():
    pq = PriorityQueue()
    pq.push("low", 1)
    pq.push("urgent", 10)
    pq.push("mid", 5)
    assert pq.drain() == ["urgent", "mid", "low"]


def test_stack_lifo():
    s = Stack()
    for x in (1, 2, 3):
        s.push(x)
    assert s.pop() == 3 and s.peek() == 2
    assert s.to_list() == [2, 1]


def test_graph_dijkstra_and_mst():
    g = Graph()
    g.add_edge("A", "B", 4)
    g.add_edge("A", "C", 1)
    g.add_edge("C", "B", 2)
    g.add_edge("B", "D", 1)
    g.add_edge("C", "D", 5)
    path, dist = dijkstra(g, "A", "D")
    assert path == ["A", "C", "B", "D"] and dist == 4
    assert dijkstra(g, "A", "Z") == (None, None)
    edges, total = kruskal_mst(g)
    assert len(edges) == 3 and total == 4  # A-C 1, C-B 2, B-D 1


def test_bst_sorted_order():
    bst = BST()
    for key in (5, 3, 8, 1, 4):
        bst.insert(key, str(key))
    assert [k for k, _ in bst.inorder()] == [1, 3, 4, 5, 8]
    assert [k for k, _ in bst.sorted_desc()] == [8, 5, 4, 3, 1]
    assert bst.search(4) == "4" and bst.search(99) is None


def test_trie_prefix_search():
    trie = Trie()
    trie.insert("Muhammad Fouz Khan", 1)
    trie.insert("Fouz", 1)
    trie.insert("Fatima Khan", 2)
    assert trie.search_prefix("fou") == [1]
    assert set(trie.search_prefix("fa")) == {2}
    assert trie.search_prefix("xyz") == []


def test_sorting_algorithms():
    data = [5, 2, 9, 1, 7, 2]
    expected = [1, 2, 2, 5, 7, 9]
    assert quick_sort(data) == expected
    assert merge_sort(data) == expected
    assert bubble_sort(data) == expected
    people = [{"name": "Zara"}, {"name": "Ali"}]
    assert [p["name"] for p in merge_sort(people, key=lambda p: p["name"])] == ["Ali", "Zara"]
