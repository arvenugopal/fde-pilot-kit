"""Find files with the same content, and remove copies safely."""
import hashlib
import os
import shutil
import stat
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

CHUNK = 1024 * 1024


# [region scan]
@dataclass
class Scan:
    files: list[Path] = field(default_factory=list)
    empty: list[Path] = field(default_factory=list)
    hard_links: list[tuple[Path, Path]] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)

def scan(root: Path) -> Scan:
    """Collect regular files. Every inode appears only once."""
    result = Scan()
    first_name: dict[tuple[int, int], Path] = {}

    def note(error: OSError) -> None:
        result.skipped.append((str(error.filename), str(error)))

    for folder, folders, names in os.walk(root, onerror=note):
        folders.sort()                        # same order on every run
        for name in sorted(names):
            path = Path(folder, name)
            try:
                info = path.lstat()           # does not follow symlinks
            except OSError as error:
                note(error)
                continue
            if not stat.S_ISREG(info.st_mode):
                continue                      # symlink, pipe, socket
            if info.st_size == 0:
                result.empty.append(path)
                continue
            inode = (info.st_dev, info.st_ino)
            if inode in first_name:
                result.hard_links.append((first_name[inode], path))
            else:
                first_name[inode] = path
                result.files.append(path)
    return result
# [end scan]


# [region find]
def file_size(path: Path) -> int:
    return path.stat().st_size

def head_hash(path: Path) -> bytes:
    with path.open("rb") as file:
        return hashlib.sha256(file.read(4096)).digest()

def full_hash(path: Path) -> bytes:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").digest()

def split(group: list[Path], key: Callable, found: Scan) -> list[list[Path]]:
    """Split one group by a key. Drop files that have no partner."""
    parts = defaultdict(list)
    for path in group:
        try:
            parts[key(path)].append(path)
        except OSError as error:              # deleted, no permission
            found.skipped.append((str(path), str(error)))
    return [part for part in parts.values() if len(part) > 1]

def find_duplicates(root: Path) -> tuple[list[list[Path]], Scan]:
    found = scan(root)
    groups = [found.files]
    for key in (file_size, head_hash, full_hash):      # cheap to expensive
        groups = [part for group in groups
                  for part in split(group, key, found)]
    return groups, found
# [end find]


# [region remove]
def same_bytes(first: Path, second: Path) -> bool:
    with first.open("rb") as one, second.open("rb") as two:
        while True:
            a, b = one.read(CHUNK), two.read(CHUNK)
            if a != b:
                return False
            if not a:
                return True

def remove_copies(groups: list[list[Path]], root: Path, trash: Path,
                  really: bool = False) -> list[tuple[Path, Path]]:
    """Keep the first file of each group. Move the others to trash."""
    if trash.resolve().is_relative_to(root.resolve()):
        raise ValueError("trash must be outside the scanned folder")
    if trash.exists():
        raise ValueError("use a new trash folder")     # no overwriting
    moved = []
    for keep, *copies in groups:
        for copy in copies:
            try:
                if keep.samefile(copy) or not same_bytes(keep, copy):
                    continue                  # changed since the scan
            except OSError:
                continue                      # one is gone: touch nothing
            target = trash / f"{len(moved):05d}_{copy.name}"
            if really:
                trash.mkdir(parents=True, exist_ok=True)
                shutil.move(copy, target)
            moved.append((copy, target))
    return moved
# [end remove]


# [region near]
def shingles(text: str, size: int = 3) -> set[tuple[str, ...]]:
    words = text.lower().split()
    if len(words) <= size:
        return {tuple(words)}
    return {tuple(words[i:i + size]) for i in range(len(words) - size + 1)}


def similarity(first: str, second: str) -> float:
    """Jaccard: shared shingles divided by all shingles."""
    a, b = shingles(first), shingles(second)
    return len(a & b) / len(a | b)
# [end near]
