"""Problem 5: stream an answer to the terminal and to a browser."""
import json
import sys
from collections.abc import AsyncGenerator, Callable, Generator
from contextlib import closing
from typing import Any, TextIO

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import Response, StreamingResponse
from starlette.routing import Route


# [region terminal]
def print_stream(parts: Generator[str, None, None],
                 out: TextIO = sys.stdout) -> tuple[str, str]:
    """Print each part at once. Give back the text and how it ended."""
    text, status = "", "done"
    try:
        with closing(parts):               # also closes the connection
            for part in parts:
                text += part
                out.write(part)
                out.flush()                # or the user sees it too late
    except KeyboardInterrupt:              # the user pressed Ctrl+C
        status = "stopped"
    except (ConnectionError, TimeoutError):
        status = "broken"
    if status != "done":
        out.write(f"\n[{status}: this answer is not complete]")
    out.write("\n")
    return text, status
# [end terminal]


# [region sse]
def sse(event: str, data: dict[str, Any]) -> str:
    # json.dumps writes a line break as \n, so data stays one line.
    # The empty line at the end sends the event.
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def events(parts: AsyncGenerator[str, None],
                 ) -> AsyncGenerator[str, None]:
    try:
        async for part in parts:
            yield sse("delta", {"text": part})
        yield sse("done", {})
    except Exception:                      # log the details here
        # The status 200 is already sent. So the error is an event.
        yield sse("error", {"text": "The answer broke off. Try again."})
    finally:
        await parts.aclose()               # stop the model, stop the cost
# [end sse]


Start = Callable[[str], AsyncGenerator[str, None]]


def make_app(start_model: Start) -> Starlette:
    async def chat(request: Request) -> Response:
        try:
            body = await request.json()
        except ValueError:                 # not JSON
            body = None
        question = body.get("question") if isinstance(body, dict) else None
        if not isinstance(question, str) or not question.strip():
            return Response("question is missing", status_code=400)
        # [region send]
        return StreamingResponse(
            events(start_model(question)), media_type="text/event-stream",
            headers={"Cache-Control": "no-cache",
                     "X-Accel-Buffering": "no"})   # nginx: do not wait
        # [end send]
    return Starlette(routes=[Route("/chat", chat, methods=["POST"])])
