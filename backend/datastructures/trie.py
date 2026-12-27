"""Trie (prefix tree). Used for instant student search by name/roll prefix."""


class _TrieNode:
    __slots__ = ("children", "values")

    def __init__(self):
        self.children = {}
        self.values = []  # ids of entries ending / passing with full word stored


class Trie:
    def __init__(self):
        self.root = _TrieNode()

    def insert(self, word, value):
        node = self.root
        for ch in str(word).lower():
            node = node.children.setdefault(ch, _TrieNode())
        if value not in node.values:
            node.values.append(value)

    def _find_node(self, prefix):
        node = self.root
        for ch in str(prefix).lower():
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def search_prefix(self, prefix):
        """All values whose inserted word starts with prefix (deduped, stable)."""
        node = self._find_node(prefix)
        if node is None:
            return []
        out, seen = [], set()
        stack = [node]
        while stack:
            cur = stack.pop()
            for v in cur.values:
                if v not in seen:
                    seen.add(v)
                    out.append(v)
            stack.extend(cur.children.values())
        return out

    def contains_word(self, word):
        node = self._find_node(word)
        return bool(node and node.values)
