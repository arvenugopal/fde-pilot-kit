import asyncio

import pytest

from jump_loop import run_fast
from stream_consumer import BadMessage, Consumer, Message


# [region fakes]
class FakeSink:
    def __init__(self, delay: float = 0.0, bad: set[int] = frozenset(),
                 failures: int = 0) -> None:
        self.delay, self.bad, self.failures = delay, bad, failures
        self.stored: list[int] = []
        self.sizes: list[int] = []
        self.dead: list[int] = []
        self.committed = -1
        self.calls = 0

    async def write(self, batch: list[Message]) -> None:
        self.calls += 1
        await asyncio.sleep(self.delay)
        if self.failures:
            self.failures -= 1
            raise ConnectionError("database is down")
        if any(message.offset in self.bad for message in batch):
            raise BadMessage("cannot parse")      # all or nothing
        self.stored += [message.offset for message in batch]
        self.sizes.append(len(batch))

    async def dead_letter(self, message: Message, reason: str) -> None:
        self.dead.append(message.offset)

    async def commit(self, offset: int) -> None:
        self.committed = offset


class FakeSource:
    """Counts how many messages were taken from it."""

    def __init__(self, count: int, gap: float = 0.0,
                 then_wait: bool = False) -> None:
        self.count, self.gap, self.then_wait = count, gap, then_wait
        self.taken = 0

    async def __aiter__(self):
        for offset in range(self.count):
            if self.gap:
                await asyncio.sleep(self.gap)
            self.taken += 1
            yield Message(offset, "x")
        if self.then_wait:
            await asyncio.sleep(1_000_000)
# [end fakes]


# [region test]
# [region slow]
def test_slow_sink_slows_down_the_source():
    async def main() -> None:
        sink, source = FakeSink(delay=1.0), FakeSource(10_000)
        consumer = Consumer(sink, max_queue=50, batch_size=10)
        task = asyncio.create_task(consumer.run(source))
        for _ in range(200):
            await asyncio.sleep(1)
            waiting = source.taken - len(sink.stored)
            assert waiting <= 50 + 10 + 1     # queue + batch + one in hand
        await task
        assert sink.stored == list(range(10_000))
    run_fast(main())
# [end slow]


def test_small_batches_do_not_wait_for_ever():
    async def main() -> None:
        sink = FakeSink()
        source = FakeSource(3, gap=0.1, then_wait=True)
        consumer = Consumer(sink, batch_size=100, max_wait=1.0)
        task = asyncio.create_task(consumer.run(source))
        await asyncio.sleep(1.01)
        assert sink.stored == [0, 1, 2]       # written after 1 second
        consumer.stop()
        await task
    run_fast(main())


def test_stop_stores_everything_that_was_read():
    async def main() -> None:
        sink = FakeSink(delay=0.5)
        source = FakeSource(1_000, then_wait=True)
        consumer = Consumer(sink, max_queue=100, batch_size=10)
        task = asyncio.create_task(consumer.run(source))
        await asyncio.sleep(2)
        consumer.stop()
        await task
        done = len(sink.stored)
        assert sink.stored == list(range(done)) and sink.committed == done - 1
        assert source.taken - done <= 1       # one message was in hand
    run_fast(main())


def test_poison_message_goes_to_dead_letters():
    sink = FakeSink(bad={37, 38})
    run_fast(Consumer(sink, batch_size=100).run(FakeSource(100)))
    assert sink.dead == [37, 38] and sink.committed == 99
    assert sink.stored == [n for n in range(100) if n not in (37, 38)]


def test_broken_database_loses_nothing():
    sink = FakeSink(failures=99)
    with pytest.raises(ConnectionError):
        run_fast(Consumer(sink).run(FakeSource(100)))
    assert sink.committed == -1 and sink.dead == []
# [end test]


def test_short_outage_is_survived():
    sink = FakeSink(failures=2)
    run_fast(Consumer(sink, batch_size=10).run(FakeSource(25)))
    assert sink.stored == list(range(25)) and sink.sizes == [10, 10, 5]


def test_broken_database_does_not_hang_with_a_full_queue():
    sink = FakeSink(failures=99)
    with pytest.raises(ConnectionError):
        run_fast(Consumer(sink, max_queue=5, batch_size=2)
                 .run(FakeSource(1_000)))


def test_empty_source():
    sink = FakeSink()
    run_fast(Consumer(sink).run(FakeSource(0)))
    assert sink.calls == 0 and sink.committed == -1


def test_source_error_is_raised_after_the_queue_is_stored():
    async def broken():
        for offset in range(5):
            yield Message(offset, "x")
        raise ConnectionError("stream closed")

    sink = FakeSink(delay=0.1)
    with pytest.raises(ConnectionError, match="stream closed"):
        run_fast(Consumer(sink, batch_size=2).run(broken()))
    assert sink.stored == [0, 1, 2, 3, 4] and sink.committed == 4


def test_stop_before_start_and_stop_twice():
    async def main() -> None:
        sink = FakeSink()
        consumer = Consumer(sink)
        consumer.stop()
        await consumer.run(FakeSource(10, then_wait=True))
        assert sink.stored == []
        other = Consumer(sink)
        task = asyncio.create_task(other.run(FakeSource(5, then_wait=True)))
        await asyncio.sleep(0.1)
        other.stop()
        other.stop()
        await task
        assert sink.stored == [0, 1, 2, 3, 4]
    run_fast(main())


def test_number_of_writes_for_one_bad_message():
    worst = 0
    for bad in range(100):
        sink = FakeSink(bad={bad})
        run_fast(Consumer(sink, batch_size=100).run(FakeSource(100)))
        assert sink.dead == [bad]
        worst = max(worst, sink.calls)
    assert worst == 15
