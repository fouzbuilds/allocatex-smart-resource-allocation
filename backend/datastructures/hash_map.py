"""HashMap with separate chaining. Used for O(1) roll-number -> seat lookup."""


class HashMap:
    def __init__(self, capacity=64):
        self.capacity = max(8, capacity)
        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0

    def _hash(self, key):
        h = 0
        for ch in str(key):
            h = (h * 31 + ord(ch)) % (2 ** 32)
        return h

    def bucket_index(self, key):
        return self._hash(key) % self.capacity

    def put(self, key, value):
        idx = self.bucket_index(key)
        for pair in self.buckets[idx]:
            if pair[0] == key:
                pair[1] = value
                return
        self.buckets[idx].append([key, value])
        self.size += 1
        if self.size > self.capacity * 0.75:
            self._resize()

    def _resize(self):
        old = self.buckets
        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0
        for bucket in old:
            for k, v in bucket:
                self.put(k, v)

    def get(self, key, default=None):
        for k, v in self.buckets[self.bucket_index(key)]:
            if k == key:
                return v
        return default

    def contains(self, key):
        return self.get(key) is not None

    def remove(self, key):
        idx = self.bucket_index(key)
        for i, (k, _v) in enumerate(self.buckets[idx]):
            if k == key:
                del self.buckets[idx][i]
                self.size -= 1
                return True
        return False

    def keys(self):
        return [k for b in self.buckets for k, _ in b]

    def __len__(self):
        return self.size
