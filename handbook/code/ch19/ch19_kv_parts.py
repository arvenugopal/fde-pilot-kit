"""Save a store in files of limited size. Not printed in the book."""
from pathlib import Path


def save_parts(data: bytes, folder: Path, number: int,
               size: int = 1024) -> None:
    """`number` must be new for each save. The index file comes last."""
    count = 0
    for start in range(0, len(data), size):
        part = folder / f"s{number}-part-{count}"
        part.write_bytes(data[start:start + size])
        count += 1
    temp = folder / "index.tmp"
    temp.write_text(f"{number} {count}")
    temp.replace(folder / "index")          # from now on the new save
    for old in folder.glob("s*-part-*"):
        if not old.name.startswith(f"s{number}-"):
            old.unlink()


def load_parts(folder: Path) -> bytes:
    number, count = (folder / "index").read_text().split()
    return b"".join((folder / f"s{number}-part-{i}").read_bytes()
                    for i in range(int(count)))
