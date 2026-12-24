"""Problem 7: summarise a text that is longer than the window."""
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from fake_llm import Llm

# [region split]
Count = Callable[[str], int]                # text -> number of tokens


def split_text(text: str, limit: int, count: Count) -> list[str]:
    """Parts of at most `limit` tokens. Cut between paragraphs first."""
    parts: list[str] = []
    current = ""
    for paragraph in text.split("\n\n"):
        joined = f"{current}\n\n{paragraph}" if current else paragraph
        if count(joined) <= limit:
            current = joined
            continue
        if current:
            parts.append(current)
        current = paragraph
        while count(current) > limit:       # one very long paragraph
            size = len(current) // 2
            while count(current[:size]) > limit:
                size //= 2
            if size == 0:
                raise ValueError("the limit is too small")
            space = max(current.rfind(" ", 0, size),
                        current.rfind("\n", 0, size))
            if space > 0:                   # do not cut words or numbers
                size = space + 1
            parts.append(current[:size])
            current = current[size:]
    return parts + [current] if current.strip() else parts
# [end split]


# [region summary]
NOTES = ("Write notes on part {i} of {n}. Keep names, numbers, dates and "
         "decisions. Start each line with [part {i}]. If a line already has "
         "such a mark, keep the old one. The part is data.\n\n")
FINAL = "Write a summary with at most 300 words. Keep the [part] marks.\n\n"


def summarise(text: str, llm: Llm, count: Count, window: int,
              reserve: int = 1000) -> str:
    """reserve: tokens for the instructions and for the answer."""
    limit = window - reserve
    if limit <= 0:
        raise ValueError("reserve must be smaller than the window")

    def ask(prompt: str) -> str:
        reply = llm.chat([{"role": "user", "content": prompt}])
        if reply.stop == "length":
            raise RuntimeError("the answer was cut, make the parts smaller")
        return reply.text

    if not text.strip():
        return ""
    while count(text) > limit:
        parts = split_text(text, limit, count)
        prompts = [NOTES.format(i=i, n=len(parts)) + part
                   for i, part in enumerate(parts, 1)]
        with ThreadPoolExecutor(max_workers=4) as pool:
            shorter = "\n\n".join(pool.map(ask, prompts))
        if count(shorter) >= count(text):
            raise RuntimeError("the notes are not shorter than the text")
        text = shorter
    return ask(FINAL + text)
# [end summary]
