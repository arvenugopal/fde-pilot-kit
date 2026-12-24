import os
from pathlib import Path

import pytest

import dedupe
from dedupe import find_duplicates, remove_copies, same_bytes, similarity


def write(root: Path, name: str, data: bytes) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def names(groups: list[list[Path]], root: Path) -> list[list[str]]:
    return [[p.relative_to(root).as_posix() for p in g] for g in groups]


# [region test]
def test_only_real_copies_are_found(tmp_path):
    big = b"x" * 5000
    write(tmp_path, "a.txt", big + b"1")
    write(tmp_path, "b/copy.txt", big + b"1")
    write(tmp_path, "same_head.txt", big + b"2")      # same size and head
    write(tmp_path, "same_size.txt", b"y" * 5001)
    write(tmp_path, "empty1", b"")
    write(tmp_path, "empty2", b"")
    os.link(tmp_path / "a.txt", tmp_path / "hard")    # same file, new name
    os.symlink(tmp_path / "a.txt", tmp_path / "soft")
    os.symlink(tmp_path, tmp_path / "b" / "loop")     # link to the parent
    os.mkfifo(tmp_path / "pipe")                      # reading would hang

    groups, found = find_duplicates(tmp_path)

    assert names(groups, tmp_path) == [["a.txt", "b/copy.txt"]]
    assert len(found.empty) == 2 and len(found.hard_links) == 1


# [region last]
def test_the_last_copy_is_never_removed(tmp_path):
    root = tmp_path / "data"
    for name in "abc":
        write(root, name, b"same")
    groups, _ = find_duplicates(root)
    assert remove_copies(groups, root, tmp_path / "dry")
    assert (root / "b").exists()                      # only a plan

    (root / "a").write_bytes(b"new!")                 # keeper has changed
    assert remove_copies(groups, root, tmp_path / "t1", really=True) == []
    (root / "a").unlink()                             # keeper has gone
    assert remove_copies(groups, root, tmp_path / "t2", really=True) == []
    assert (root / "b").exists() and (root / "c").exists()
# [end last]
# [end test]


def test_remove_moves_files_and_keeps_the_first(tmp_path):
    root, trash = tmp_path / "data", tmp_path / "trash"
    write(root, "keep.txt", b"same")
    write(root, "x/keep.txt", b"same")
    write(root, "y/keep.txt", b"same")
    groups, _ = find_duplicates(root)
    moved = remove_copies(groups, root, trash, really=True)
    assert len(moved) == 2
    assert sorted(p.name for p in trash.iterdir()) == [
        "00000_keep.txt", "00001_keep.txt"]
    assert (root / "keep.txt").read_bytes() == b"same"
    assert find_duplicates(root)[0] == []
    with pytest.raises(ValueError, match="new trash"):
        remove_copies(groups, root, trash, really=True)


def test_trash_inside_the_folder_is_refused(tmp_path):
    """Else the next run finds the trash and keeps the wrong copy."""
    for name in "abc":
        write(tmp_path, name, b"same")
    groups, _ = find_duplicates(tmp_path)
    for trash in (tmp_path, tmp_path / "trash", tmp_path / "x/../trash"):
        with pytest.raises(ValueError, match="outside"):
            remove_copies(groups, tmp_path, trash, really=True)
    assert len(list(tmp_path.iterdir())) == 3


def test_no_trash_folder_if_nothing_was_moved(tmp_path):
    root, trash = tmp_path / "data", tmp_path / "trash"
    write(root, "a", b"one")
    assert remove_copies([], root, trash, really=True) == []
    assert not trash.exists()


def test_empty_folder_and_missing_folder(tmp_path):
    groups, found = find_duplicates(tmp_path)
    assert groups == [] and found.skipped == []
    groups, found = find_duplicates(tmp_path / "missing")
    assert groups == [] and len(found.skipped) == 1


def test_a_file_that_cannot_be_read_is_reported(tmp_path, monkeypatch):
    for name in "abc":
        write(tmp_path, name, b"same")
    real = dedupe.full_hash

    def broken(path: Path) -> bytes:
        if path.name == "b":
            raise PermissionError(13, "no permission", str(path))
        return real(path)

    monkeypatch.setattr(dedupe, "full_hash", broken)
    groups, found = dedupe.find_duplicates(tmp_path)
    assert names(groups, tmp_path) == [["a", "c"]]
    assert len(found.skipped) == 1 and "no permission" in found.skipped[0][1]


def test_unicode_names_and_big_file(tmp_path):
    data = bytes(range(256)) * 12_000                  # 3 MB, three chunks
    first = write(tmp_path, "Übung ß.bin", data)
    second = write(tmp_path, "日本.bin", data)
    third = write(tmp_path, "last_byte.bin", data[:-1] + b"\x00")
    assert same_bytes(first, second) and not same_bytes(first, third)
    assert len(find_duplicates(tmp_path)[0][0]) == 2


def test_same_answer_as_the_simple_slow_way(tmp_path):
    import random
    rng = random.Random(1)
    for n in range(300):
        head = bytes([rng.randint(0, 1)]) * rng.choice([1, 4095, 4096, 4097])
        write(tmp_path, f"d{n % 7}/f{n}", head + bytes([rng.randint(0, 2)]))
    slow: dict[bytes, set[Path]] = {}
    for path in tmp_path.rglob("f*"):
        slow.setdefault(path.read_bytes(), set()).add(path)
    expected = {frozenset(g) for g in slow.values() if len(g) > 1}
    assert {frozenset(g) for g in find_duplicates(tmp_path)[0]} == expected


def test_similarity():
    old = "the return period is thirty days after delivery of the goods"
    new = "the return period is fourteen days after delivery of the goods"
    assert similarity(old, old) == 1
    assert 0.3 < similarity(old, new) < 0.6
    assert similarity(old, "a completely different text about cats") == 0
    assert similarity("", "") == 1
    assert similarity("two words", "Two  words") == 1
