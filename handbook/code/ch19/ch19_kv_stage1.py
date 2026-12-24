"""Key-value store, stage 1: save and load as bytes."""
import os
import struct
import zlib
from pathlib import Path

# [region format]
MAGIC = b"KV1\n"                  # file type and version


class CorruptData(ValueError):
    """The bytes are not a complete, undamaged store."""


def to_bytes(text: str) -> bytes:
    return text.encode("utf-8")


def to_text(raw: bytes) -> str:
    return raw.decode("utf-8")


def pack(raw: bytes) -> bytes:
    """4 bytes for the length, then the data itself."""
    return struct.pack(">I", len(raw)) + raw


class Reader:
    def __init__(self, data: bytes) -> None:
        self._data, self._pos = data, 0

    def take(self, count: int) -> bytes:
        end = self._pos + count
        if end > len(self._data):
            raise CorruptData("the data ends too early")
        part = self._data[self._pos:end]
        self._pos = end
        return part

    def take_packed(self) -> bytes:
        (length,) = struct.unpack(">I", self.take(4))
        return self.take(length)

    def at_end(self) -> bool:
        return self._pos == len(self._data)
# [end format]


# [region store]
class KVStore:
    def __init__(self) -> None:
        self._data: dict[str, str] = {}

    def set(self, key: str, value: str) -> None:
        to_bytes(key)                       # fail now, not in dumps()
        to_bytes(value)
        self._data[key] = value

    def get(self, key: str) -> str | None:
        return self._data.get(key)

    def delete(self, key: str) -> bool:
        return self._data.pop(key, None) is not None

    def dumps(self) -> bytes:
        parts = [MAGIC]
        for key, value in self._data.items():
            parts.append(pack(to_bytes(key)))
            parts.append(pack(to_bytes(value)))
        body = b"".join(parts)
        return body + struct.pack(">I", zlib.crc32(body))

    def loads(self, data: bytes) -> None:
        """Replace the content. If this fails, nothing changes."""
        if not data.startswith(MAGIC):
            raise CorruptData("wrong file type or version")
        body, checksum = data[:-4], data[-4:]
        if struct.pack(">I", zlib.crc32(body)) != checksum:
            raise CorruptData("the checksum does not match")
        reader = Reader(body)
        reader.take(len(MAGIC))
        fresh: dict[str, str] = {}
        try:
            while not reader.at_end():
                key = to_text(reader.take_packed())
                fresh[key] = to_text(reader.take_packed())
        except UnicodeDecodeError as err:
            raise CorruptData("the text is not valid UTF-8") from err
        self._data = fresh
# [end store]

    # [region file]
    def save(self, path: Path) -> None:
        temp = path.with_name(path.name + ".tmp")
        with open(temp, "wb") as file:
            file.write(self.dumps())
            file.flush()
            os.fsync(file.fileno())         # really on the disk now
        os.replace(temp, path)              # old file or new, never half

    def load(self, path: Path) -> None:
        self.loads(path.read_bytes())
    # [end file]


# [region chunks]
def split(data: bytes, size: int) -> list[bytes]:
    """Cut the data into files of at most `size` bytes."""
    return [data[i:i + size] for i in range(0, len(data), size)]
# [end chunks]
