"""LRU cache, stage 1: two ways to build it."""
from collections import OrderedDict


# [region stage1]
class LRUCache:
    """Keeps at most `capacity` items. Drops the least recently used."""

    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._capacity = capacity
        self._data: OrderedDict[str, object] = OrderedDict()

    def get(self, key: str, default: object = None) -> object:
        if key not in self._data:
            return default
        self._data.move_to_end(key)         # now the most recent
        return self._data[key]

    def put(self, key: str, value: object) -> None:
        self._data[key] = value
        self._data.move_to_end(key)
        if len(self._data) > self._capacity:
            self._data.popitem(last=False)  # first = oldest
# [end stage1]

    def __len__(self) -> int:
        return len(self._data)


# [region linked]
class Node:
    def __init__(self, key: str = "", value: object = None) -> None:
        self.key, self.value = key, value
        self.prev = self.next = self


class LinkedLRU:
    """The same cache with a dict and our own doubly linked list."""

    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._capacity = capacity
        self._nodes: dict[str, Node] = {}
        self._end = Node()     # end.next = oldest, end.prev = newest

    def _unlink(self, node: Node) -> None:
        node.prev.next, node.next.prev = node.next, node.prev

    def _append(self, node: Node) -> None:
        newest = self._end.prev
        node.prev, node.next = newest, self._end
        newest.next = self._end.prev = node

    def get(self, key: str, default: object = None) -> object:
        node = self._nodes.get(key)
        if node is None:
            return default
        self._unlink(node)
        self._append(node)
        return node.value

    def put(self, key: str, value: object) -> None:
        if key in self._nodes:
            self._unlink(self._nodes[key])
        self._nodes[key] = node = Node(key, value)
        self._append(node)
        if len(self._nodes) > self._capacity:
            oldest = self._end.next
            self._unlink(oldest)
            del self._nodes[oldest.key]
# [end linked]
