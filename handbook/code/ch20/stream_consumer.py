"""Read a stream, write batches, never fill the memory."""
import asyncio
from collections.abc import AsyncIterable
from dataclasses import dataclass
from typing import Any, Protocol


# [region types]
@dataclass(frozen=True)
class Message:
    offset: int                 # position in the stream
    data: Any

class BadMessage(Exception):
    """The sink refuses the data. Trying again will not help."""

class Sink(Protocol):
    async def write(self, batch: list[Message]) -> None: ...
    async def dead_letter(self, message: Message, reason: str) -> None: ...
    async def commit(self, offset: int) -> None: ...
# [end types]


# [region consumer]
class Consumer:
    def __init__(self, sink: Sink, *, max_queue: int = 1000,
                 batch_size: int = 100, max_wait: float = 1.0,
                 tries: int = 3) -> None:
        self.sink, self.tries = sink, tries
        self.batch_size, self.max_wait = batch_size, max_wait
        self.queue: asyncio.Queue[Message] = asyncio.Queue(max_queue)
        self.reader: asyncio.Task[None] | None = None
        self.stopped = False

    def stop(self) -> None:
        """Read nothing new. Finish what is already in the queue."""
        self.stopped = True
        if self.reader:
            self.reader.cancel()

    async def run(self, source: AsyncIterable[Message]) -> None:
        if self.stopped:
            return
        self.reader = asyncio.create_task(self._read(source))
        try:
            while not (self.reader.done() and self.queue.empty()):
                batch = await self._next_batch()
                if batch:
                    await self._store(batch)
                    await self.sink.commit(batch[-1].offset)
        finally:
            self.reader.cancel()
            await asyncio.wait({self.reader})
        if not self.reader.cancelled():
            self.reader.result()          # raise an error of the source

    async def _read(self, source: AsyncIterable[Message]) -> None:
        async for message in source:
            await self.queue.put(message)     # waits while queue is full

    async def _next_batch(self) -> list[Message]:
        """Stop at batch_size messages or after max_wait seconds."""
        batch: list[Message] = []
        end = asyncio.get_running_loop().time() + self.max_wait
        try:
            async with asyncio.timeout_at(end):
                while len(batch) < self.batch_size:
                    batch.append(await self.queue.get())
        except TimeoutError:
            pass
        return batch
# [end consumer]

    # [region store]
    async def _store(self, batch: list[Message]) -> None:
        """Write a batch. Cut it in halves to find a poison message."""
        try:
            await self._write(batch)
        except BadMessage as error:
            if len(batch) == 1:
                await self.sink.dead_letter(batch[0], str(error))
                return
            middle = len(batch) // 2
            await self._store(batch[:middle])
            await self._store(batch[middle:])

    async def _write(self, batch: list[Message]) -> None:
        for attempt in range(self.tries):
            try:
                return await self.sink.write(batch)
            except ConnectionError:           # the sink is down
                if attempt + 1 == self.tries:
                    raise                     # stop, commit nothing
                await asyncio.sleep(2 ** attempt)
    # [end store]
