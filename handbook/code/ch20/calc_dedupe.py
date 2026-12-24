"""How many bytes does the staged search read? And other numbers."""
import os
import tempfile
from pathlib import Path

import dedupe
from dedupe import find_duplicates, similarity

MB = 1024 * 1024


def main() -> None:
    read = 0
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for n in range(95):                    # all 100 have the same size
            (root / f"f{n}").write_bytes(os.urandom(MB))
        same = os.urandom(MB)                  # 5 copies of one file
        for n in range(5):
            (root / f"copy{n}").write_bytes(same)
        total = sum(p.stat().st_size for p in root.iterdir())
        for name, size in (("head_hash", 4096), ("full_hash", None)):
            real = getattr(dedupe, name)

            def counted(path, real=real, size=size):
                nonlocal read
                read += size or path.stat().st_size
                return real(path)
            setattr(dedupe, name, counted)
        groups, _ = find_duplicates(root)
    print("groups:", [len(g) for g in groups])
    print(f"simple way reads {total / MB:.1f} MB, "
          f"staged way reads {read / MB:.1f} MB")
    print("pairs for 10,000 documents:", 10_000 * 9_999 // 2)
    old = "the return period is thirty days after delivery of the goods"
    new = "the return period is fourteen days after delivery of the goods"
    print(f"similarity: {similarity(old, new):.2f}")


if __name__ == "__main__":
    main()
