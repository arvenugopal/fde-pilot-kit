import asyncio
import time

import pytest

from jump_loop import run_fast


# [region test]
def test_one_hour_passes_at_once():
    async def main() -> float:
        await asyncio.sleep(3600)
        return asyncio.get_running_loop().time()

    started = time.monotonic()
    assert run_fast(main()) == pytest.approx(3600)
    assert time.monotonic() - started < 5
# [end test]


def test_order_and_timeouts_are_right():
    seen = []

    async def note(name: str, delay: float) -> None:
        await asyncio.sleep(delay)
        seen.append(name)

    async def main() -> None:
        await asyncio.gather(note("b", 2), note("a", 1), note("c", 3))
        with pytest.raises(TimeoutError):
            async with asyncio.timeout(10):
                await asyncio.sleep(11)

    run_fast(main())
    assert seen == ["a", "b", "c"]


def test_deadlock_is_reported():
    async def main() -> None:
        await asyncio.Event().wait()

    with pytest.raises(RuntimeError, match="deadlock"):
        run_fast(main())
