"""LIFO Stack. Used to surface most-recent activity first."""


class Stack:
    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        return self._items.pop() if self._items else None

    def peek(self):
        return self._items[-1] if self._items else None

    def is_empty(self):
        return not self._items

    def to_list(self):
        return list(reversed(self._items))  # top first

    def __len__(self):
        return len(self._items)
