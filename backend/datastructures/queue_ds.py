"""FIFO Queue on a circular buffer. Used for exam check-in and dispatch jobs."""


class Queue:
    def __init__(self, capacity=16):
        self._buf = [None] * max(4, capacity)
        self._head = 0
        self._size = 0

    def enqueue(self, item):
        if self._size == len(self._buf):
            self._grow()
        self._buf[(self._head + self._size) % len(self._buf)] = item
        self._size += 1

    def _grow(self):
        old = self.to_list()
        self._buf = [None] * (len(self._buf) * 2)
        for i, item in enumerate(old):
            self._buf[i] = item
        self._head = 0

    def dequeue(self):
        if self.is_empty():
            return None
        item = self._buf[self._head]
        self._buf[self._head] = None
        self._head = (self._head + 1) % len(self._buf)
        self._size -= 1
        return item

    def peek(self):
        return None if self.is_empty() else self._buf[self._head]

    def is_empty(self):
        return self._size == 0

    def to_list(self):
        return [self._buf[(self._head + i) % len(self._buf)] for i in range(self._size)]

    def __len__(self):
        return self._size
