"""Binary-heap PriorityQueue: highest priority dequeues first.

Used for invigilator duty allocation (experience) and urgent-village
dispatch ordering (urgency, then population).
"""


class PriorityQueue:
    def __init__(self):
        self._heap = []  # (priority, tiebreak_counter, item)
        self._counter = 0

    def push(self, item, priority):
        self._heap.append((priority, -self._counter, item))
        self._counter += 1
        self._bubble_up(len(self._heap) - 1)

    def _bubble_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self._heap[i][:2] <= self._heap[parent][:2]:
                break
            self._heap[i], self._heap[parent] = self._heap[parent], self._heap[i]
            i = parent

    def pop(self):
        if not self._heap:
            return None
        top = self._heap[0][2]
        last = self._heap.pop()
        if self._heap:
            self._heap[0] = last
            self._sink_down(0)
        return top

    def _sink_down(self, i):
        n = len(self._heap)
        while True:
            left, right, largest = 2 * i + 1, 2 * i + 2, i
            if left < n and self._heap[left][:2] > self._heap[largest][:2]:
                largest = left
            if right < n and self._heap[right][:2] > self._heap[largest][:2]:
                largest = right
            if largest == i:
                break
            self._heap[i], self._heap[largest] = self._heap[largest], self._heap[i]
            i = largest

    def peek(self):
        return self._heap[0][2] if self._heap else None

    def is_empty(self):
        return not self._heap

    def drain(self):
        out = []
        while not self.is_empty():
            out.append(self.pop())
        return out

    def __len__(self):
        return len(self._heap)
