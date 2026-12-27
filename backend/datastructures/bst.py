"""Binary Search Tree. In-order traversal gives sorted order.

Used for the invigilator experience leaderboard and sorted listings.
"""


class _Node:
    __slots__ = ("key", "value", "left", "right")

    def __init__(self, key, value):
        self.key, self.value = key, value
        self.left = self.right = None


class BST:
    def __init__(self):
        self.root = None
        self.size = 0

    def insert(self, key, value=None):
        self.root = self._insert(self.root, key, value)
        self.size += 1

    def _insert(self, node, key, value):
        if node is None:
            return _Node(key, value)
        if key < node.key:
            node.left = self._insert(node.left, key, value)
        else:  # duplicates go right so nothing is lost
            node.right = self._insert(node.right, key, value)
        return node

    def search(self, key):
        node = self.root
        while node:
            if key == node.key:
                return node.value
            node = node.left if key < node.key else node.right
        return None

    def inorder(self):
        out = []
        self._inorder(self.root, out)
        return out  # [(key, value), ...] ascending

    def _inorder(self, node, out):
        if node:
            self._inorder(node.left, out)
            out.append((node.key, node.value))
            self._inorder(node.right, out)

    def sorted_desc(self):
        return list(reversed(self.inorder()))

    def __len__(self):
        return self.size
