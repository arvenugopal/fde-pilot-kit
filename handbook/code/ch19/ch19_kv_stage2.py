"""Key-value store, stage 2: keys that expire."""
import struct
import time
import zlib
from collections.abc import Callable
from dataclasses import dataclass

from ch19_kv_stage1 import CorruptData, Reader, pack, to_bytes, to_text

def wall_clock_ms() -> int:
    return time.time_ns() // 1_000_000


# [region format]
MAGIC_1 = b"KV1\n"
MAGIC_2 = b"KV2\n"
NEVER = -1


@dataclass(frozen=True)
class Entry:
    value: str
    expires_ms: int = NEVER

    def is_live(self, now: int) -> bool:
        return self.expires_ms == NEVER or now < self.expires_ms
# [end format]


class KVStore:
    def __init__(self, clock: Callable[[], int] = wall_clock_ms) -> None:
        self._clock = clock
        self._data: dict[str, Entry] = {}

    # [region access]
    def set(self, key: str, value: str, ttl_ms: int | None = None) -> None:
        to_bytes(key)
        to_bytes(value)
        if ttl_ms is not None and ttl_ms <= 0:
            raise ValueError("ttl_ms must be positive")
        end = NEVER if ttl_ms is None else self._clock() + ttl_ms
        self._data[key] = Entry(value, end)

    def get(self, key: str) -> str | None:
        entry = self._data.get(key)
        if entry is None:
            return None
        if not entry.is_live(self._clock()):
            del self._data[key]                  # clean up on the way
            return None
        return entry.value
    # [end access]

    def delete(self, key: str) -> bool:
        found = self.get(key) is not None
        self._data.pop(key, None)
        return found

    def dumps(self) -> bytes:
        now = self._clock()
        parts = [MAGIC_2]
        for key, entry in self._data.items():
            if entry.is_live(now):               # do not save the dead
                parts.append(pack(to_bytes(key)))
                parts.append(pack(to_bytes(entry.value)))
                parts.append(struct.pack(">q", entry.expires_ms))
        body = b"".join(parts)
        return body + struct.pack(">I", zlib.crc32(body))

    def loads(self, data: bytes) -> None:
        magic = data[:4]
        if magic not in (MAGIC_1, MAGIC_2):
            raise CorruptData("wrong file type or version")
        body, checksum = data[:-4], data[-4:]
        if struct.pack(">I", zlib.crc32(body)) != checksum:
            raise CorruptData("the checksum does not match")
        reader = Reader(body)
        reader.take(4)
        fresh: dict[str, Entry] = {}
        try:
            # [region loop]
            while not reader.at_end():
                key = to_text(reader.take_packed())
                value = to_text(reader.take_packed())
                end = NEVER                      # version 1 has no TTL
                if magic == MAGIC_2:
                    (end,) = struct.unpack(">q", reader.take(8))
                fresh[key] = Entry(value, end)
            # [end loop]
        except UnicodeDecodeError as err:
            raise CorruptData("the text is not valid UTF-8") from err
        self._data = fresh
