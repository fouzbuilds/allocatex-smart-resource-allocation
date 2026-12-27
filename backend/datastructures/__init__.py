"""Hand-written data structures powering AllocateX (no library shortcuts)."""

from .hash_map import HashMap
from .queue_ds import Queue
from .priority_queue import PriorityQueue
from .graph import Graph
from .dijkstra import dijkstra, all_distances
from .mst import kruskal_mst, UnionFind
from .bst import BST
from .stack_ds import Stack
from .trie import Trie
from .sorting import quick_sort, merge_sort, bubble_sort

__all__ = [
    "HashMap", "Queue", "PriorityQueue", "Graph", "dijkstra", "all_distances",
    "kruskal_mst", "UnionFind", "BST", "Stack", "Trie",
    "quick_sort", "merge_sort", "bubble_sort",
]
