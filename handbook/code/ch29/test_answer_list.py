"""The answer list for playing alone: links, hidden order, all paths."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT = (ROOT / "chapters/29-mock-interviews.md").read_text()
PART = TEXT.split("## Playing alone: the answer list")[1]
PART = PART.split("## Check yourself")[0]
RULES, LIST = PART.split("### The answers")
ROW = re.compile(r"^\| \[(\d+)\]\{#answer-(\d+)\} \| (.*) \|$", re.M)
LINK = re.compile(r"\[(\d+)\]\(#answer-(\d+)\)")
ANSWERS = {int(n): text for n, _, text in ROW.findall(LIST)}


def links(text: str) -> list[int]:
    found = LINK.findall(text)
    assert all(shown == target for shown, target in found)
    return [int(shown) for shown, _ in found]


FACTS, TALK = RULES.split("### Mock 6")
START = links(TALK)


def reach(starts: list[int]) -> set[int]:
    seen: set[int] = set()
    todo = list(starts)
    while todo:
        n = todo.pop()
        if n not in seen:
            seen.add(n)
            todo += links(ANSWERS[n])
    return seen


def test_numbers_are_complete_and_all_used():
    assert [int(n) for n, _, _ in ROW.findall(LIST)] == list(
        range(1, len(ANSWERS) + 1))
    assert all(a == b for a, b, _ in ROW.findall(LIST))
    assert reach(links(RULES)) == set(ANSWERS)


def test_a_neighbour_never_tells_the_next_step():
    talk = reach(START)
    for n in talk:
        assert n + 1 not in talk
        assert not {n - 1, n + 1} & set(links(ANSWERS[n]))


def test_every_path_of_mock_6_ends_well():
    def paths(n: int, done: tuple[int, ...] = ()) -> list[tuple[int, ...]]:
        assert n not in done, "a circle"
        nexts = links(ANSWERS[n])
        if not nexts:
            return [done + (n,)]
        return [p for m in nexts for p in paths(m, done + (n,))]

    every = [p for s in START for p in paths(s)]
    assert len(every) > 20
    end = {p[-1] for p in every}
    assert len(end) == 1 and "End the call" in ANSWERS[end.pop()]
    for p in every:      # each path meets all four reasons and the twist
        words = " ".join(ANSWERS[n] for n in p)
        for i in range(1, 5):
            assert f"This is reason {i}" in words
        assert "The board visits on Monday" in words


def test_list_and_interviewer_pages_say_the_same_numbers():
    pages = {n: TEXT.split(f"## Mock {n}:")[1].split("### After")[0]
             for n in (3, 4)}
    rows = re.findall(r"^\| [^|]+ \| (\[\d.*?) \| (\[\d.*?) \|$", FACTS, re.M)
    assert len(rows) == 8
    for col, mock in ((0, 3), (1, 4)):
        for row in rows:
            text = ANSWERS[links(row[col])[0]]
            for number in re.findall(r"\d[\d,.]*\d", text):
                assert number in pages[mock], (mock, number)
    twists = re.findall(r"inute (\d+), answer (\[.*?\))", FACTS)
    assert len(twists) == 6
    for i, (minute, link) in enumerate(twists):
        said = re.search(r'"(.*)"', ANSWERS[links(link)[0]]).group(1)
        page = pages[3 if i < 3 else 4]
        assert re.search(rf"^\| {minute} \| .*{re.escape(said)}", page, re.M)
