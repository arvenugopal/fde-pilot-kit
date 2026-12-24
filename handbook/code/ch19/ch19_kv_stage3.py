"""Key-value store, stage 3: nested transactions."""
from collections.abc import Callable

from ch19_kv_stage1 import to_bytes
from ch19_kv_stage2 import NEVER, Entry, wall_clock_ms
from ch19_kv_stage2 import KVStore as SavedStore


# [region stage3]
Layer = dict[str, Entry | None]              # None means "deleted here"


class KVStore:
    def __init__(self, clock: Callable[[], int] = wall_clock_ms) -> None:
        self._clock = clock
        self._layers: list[Layer] = [{}]     # first = committed data

    def get(self, key: str) -> str | None:
        for layer in reversed(self._layers):
            if key in layer:                 # the newest layer decides
                entry = layer[key]
                if entry is None or not entry.is_live(self._clock()):
                    return None              # do not look further down
                return entry.value
        return None

    def delete(self, key: str) -> bool:
        found = self.get(key) is not None
        self._write(key, None)
        return found

    def _write(self, key: str, entry: Entry | None) -> None:
        if entry is None and len(self._layers) == 1:
            self._layers[0].pop(key, None)   # nothing below: just remove
        else:
            self._layers[-1][key] = entry

    def begin(self) -> None:
        self._layers.append({})

    def rollback(self) -> None:
        self._need_transaction()
        self._layers.pop()

    def commit(self) -> None:
        """Move the changes one layer down."""
        self._need_transaction()
        changes = self._layers.pop()
        for key, entry in changes.items():
            self._write(key, entry)

    def _need_transaction(self) -> None:
        if len(self._layers) == 1:
            raise RuntimeError("there is no open transaction")
# [end stage3]

    def set(self, key: str, value: str, ttl_ms: int | None = None) -> None:
        to_bytes(key)
        to_bytes(value)
        if ttl_ms is not None and ttl_ms <= 0:
            raise ValueError("ttl_ms must be positive")
        end = NEVER if ttl_ms is None else self._clock() + ttl_ms
        self._write(key, Entry(value, end))

    def dumps(self) -> bytes:
        """Only committed data is saved."""
        saver = SavedStore(self._clock)
        saver._data = dict(self._layers[0])
        return saver.dumps()

    def loads(self, data: bytes) -> None:
        if len(self._layers) > 1:
            raise RuntimeError("commit or roll back first")
        reader = SavedStore(self._clock)
        reader.loads(data)
        self._layers = [dict(reader._data)]
