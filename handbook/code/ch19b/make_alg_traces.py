"""Print the dry runs of the chapter.

Each function repeats the algorithm with print lines, and then checks that
its result is the same as the result of the real solution.
"""
import contextlib
import io
from collections import Counter, deque
from math import inf
from pathlib import Path

from alg_accounts import group_accounts
from alg_cheapest_route import cheapest_route
from alg_common_bits import best_and, cost_to_cover
from alg_deploy_waves import deploy_waves
from alg_free_time import free_time, merge
from alg_import_rate import lowest_rate, minutes_needed
from alg_interests import build_index, suggest
from alg_invoice_sets import matching_sets
from alg_median import RunningMedian
from alg_packs import fewest_packs
from alg_payment_run import find_run
from alg_price_wait import days_until_higher
from alg_robot import neighbours, shortest_route
from alg_stable_calls import longest_run
from alg_tree import Node, last_shared
from alg_typos import edit_distance

HERE = Path(__file__).parent


def interests():
    data = {"Ana": {"chess", "jazz", "ml"}, "Ben": {"jazz", "ml"},
            "Cem": {"jazz"}, "Dua": {"chess", "ml"}}
    index = build_index(data)
    shared = Counter()
    for topic in sorted(data["Ana"]):
        shared.update(index[topic])
        others = {k: v for k, v in sorted(shared.items()) if k != "Ana"}
        print(f"{topic:6} -> {', '.join(sorted(index[topic])):14}  "
              + "count: " + " ".join(f"{k}={v}" for k, v in others.items()))
    met = {frozenset(("Ana", "Ben"))}
    result = suggest("Ana", data, index, met)
    assert result == [("Dua", 2), ("Cem", 1)]
    print("Ben is already known. Result:", result)


def stable_calls():
    codes, allowed = [200, 500, 200, 503, 200, 200, 200], 1
    print("end  code  failures  window  best (start, length)")
    best, start, failures = (0, 0), 0, 0
    for end, code in enumerate(codes):
        failures += code >= 500
        while failures > allowed:
            failures -= codes[start] >= 500
            start += 1
        if end - start + 1 > best[1]:
            best = (start, end - start + 1)
        print(f"{end:3}  {code}  {failures:8}  {start}..{end}    {best}")
    assert best == longest_run(codes, allowed) == (2, 5)


def clock(minute):
    return f"{minute // 60}:{minute % 60:02}"


def free():
    slots = [(780, 840), (540, 600), (570, 660), (960, 1140)]
    opens, closes = 480, 1080
    print("merged booking   gap before it   minutes  free from")
    free_from, gaps = opens, []
    for start, end in [*merge(slots), (closes, closes)]:
        gap = (free_from, min(start, closes))
        gaps.append(gap)
        free_from = max(free_from, end)
        booked = f"{clock(start)}-{clock(end)}" if start < closes else "(end)"
        print(f"{booked:15}  {clock(gap[0])}-{clock(gap[1]):8} "
              f"{gap[1] - gap[0]:8}  {clock(free_from)}")
    want = [g for g in gaps if g[1] - g[0] >= 90]
    assert want == free_time(slots, opens, closes, 90)


def rate():
    documents, minutes = [30, 11, 23, 4, 20], 8
    low, high = 1, max(documents)
    print("low  high  middle  minutes needed  next step")
    while low < high:
        middle = (low + high) // 2
        need = minutes_needed(documents, middle)
        ok = need <= minutes
        step = f"works, high = {middle}" if ok else (
            f"too slow, low = {middle + 1}")
        print(f"{low:3}  {high:4}  {middle:6}  {need:14}  {step}")
        low, high = (low, middle) if ok else (middle + 1, high)
    assert low == lowest_rate(documents, minutes)
    print(f"low = high = {low}")


def prices():
    data = [7, 4, 5, 3, 9]
    wait, open_days = [None] * len(data), []
    print(f"day  price  {'closes':34}  still open")
    for day, price in enumerate(data):
        closed = []
        while open_days and data[open_days[-1]] < price:
            earlier = open_days.pop()
            wait[earlier] = day - earlier
            closed.append(f"{earlier} (wait {day - earlier})")
        open_days.append(day)
        shown = ", ".join(closed) or "-"
        print(f"{day:3}  {price:5}  {shown:34}  {open_days}")
    assert wait == days_until_higher(data)
    print("result:", wait)


def robot():
    grid = ["..#.", ".##.", "...."]
    start, goal = (0, 0), (0, 3)
    steps, queue = {start: 0}, deque([start])
    while queue:
        cell = queue.popleft()
        for near in neighbours(grid, cell):
            if grid[near[0]][near[1]] != "#" and near not in steps:
                steps[near] = steps[cell] + 1
                queue.append(near)
    for r, row in enumerate(grid):
        print(" ".join(str(steps.get((r, c), cell))
                       for c, cell in enumerate(row)))
    assert steps[goal] == len(shortest_route(grid, start, goal)) - 1


def waves():
    needs = {"web": ["api", "auth"], "api": ["db", "cache"],
             "auth": ["db"], "docs": []}
    names = sorted(set(needs) | {n for v in needs.values() for n in v})
    waiting = {n: len(needs.get(n, [])) for n in names}
    counts = " ".join(f"{n}={w}" for n, w in waiting.items() if w)
    print(f"{'at the start':27} open needs: {counts}")
    wave, result = [n for n in names if not waiting[n]], []
    while wave:
        result.append(wave)
        changed = [n for n in names if set(needs.get(n, [])) & set(wave)]
        for n in changed:
            waiting[n] -= len(set(needs[n]) & set(wave))
        after = " ".join(f"{n}={waiting[n]}" for n in changed) or "none"
        text = f"wave {len(result)}: {', '.join(wave)}"
        print(f"{text:27} open needs: {after}")
        wave = [n for n in changed if not waiting[n]]
    assert result == deploy_waves(needs)


def accounts():
    data = {"A1": ["mail:eva", "tel:111"], "A2": ["mail:kern"],
            "A3": ["tel:111", "mail:kern"], "A4": ["mail:tom"]}
    groups, owner = [], {}
    for account, contacts in data.items():
        mine, notes = {account}, []
        for contact in contacts:
            if contact in owner:
                notes.append(f"{contact} ({owner[contact]})")
            owner.setdefault(contact, account)
            for group in [g for g in groups if owner[contact] in g]:
                groups.remove(group)
                mine |= group
        groups.append(mine)
        shown = " ".join("{" + ",".join(sorted(g)) + "}" for g in groups)
        text = ", ".join(notes) or "nothing known"
        print(f"{account}: {text:32}  groups: {shown}")
    assert sorted(map(sorted, groups)) == group_accounts(data)


def route():
    legs = [("Dresden", "Berlin", 40), ("Berlin", "Hamburg", 50),
            ("Hamburg", "Oslo", 60), ("Berlin", "Oslo", 190),
            ("Dresden", "Oslo", 300)]
    best = {"Dresden": 0}
    cities = ["Dresden", "Berlin", "Hamburg", "Oslo"]
    print("legs  " + "  ".join(f"{c:>7}" for c in cities))
    for legs_used in range(4):
        print(f"{legs_used:4}  " + "  ".join(
            f"{best.get(c, '-'):>7}" for c in cities))
        longer = dict(best)
        for a, b, price in legs:
            if a in best:
                longer[b] = min(longer.get(b, inf), best[a] + price)
        if legs_used:
            assert best["Oslo"] == cheapest_route(
                legs, "Dresden", "Oslo", legs_used - 1)
        best = longer


def packs():
    sizes, quantity = [1, 10, 25], 30
    best = [0] + [inf] * quantity
    last = [0] * (quantity + 1)
    for q in range(1, quantity + 1):
        for size in sizes:
            if size <= q and best[q - size] + 1 < best[q]:
                best[q], last[q] = best[q - size] + 1, size
    shown = [0, 1, 9, 10, 11, 20, 25, 26, 30]
    print("quantity    " + "".join(f"{q:4}" for q in shown))
    print("fewest packs" + "".join(f"{best[q]:4}" for q in shown))
    print("last pack   " + "".join(f"{last[q] or '-':>4}" for q in shown))
    assert best[30] == len(fewest_packs(sizes, 30)) == 3


def typos():
    a, b = "schmit", "smith"
    table = [list(range(len(b) + 1))]
    for i, x in enumerate(a, start=1):
        row = [i]
        for j, y in enumerate(b, start=1):
            row.append(min(table[-1][j] + 1, row[j - 1] + 1,
                           table[-1][j - 1] + (x != y)))
        table.append(row)
    print("        " + "  ".join(b))
    for letter, row in zip(" " + a, table):
        print(f"  {letter}  " + "  ".join(map(str, row)))
    assert table[-1][-1] == edit_distance(a, b) == 3


def payment():
    amounts, target = [120, 80, -30, 250, 100], 300
    seen, total = {0: 0}, 0
    print("invoice  running sum  sum - 300  seen before?")
    for end, amount in enumerate(amounts, start=1):
        total += amount
        hit = total - target in seen
        answer = (f"yes, at position {seen[total - target]}" if hit
                  else "no")
        print(f"{amount:7}  {total:11}  {total - target:9}  {answer}")
        if hit:
            assert (seen[total - target], end) == find_run(amounts, target)
            print(f"run = ({seen[total - target]}, {end})")
            break
        seen.setdefault(total, end)


def bits():
    numbers, budget, k = [2, 3, 5, 11], 5, 2
    answer = 0
    print("want        cost for 2, 3, 5, 11   two cheapest  keep the bit?")
    for bit in reversed(range((max(numbers) + budget).bit_length())):
        want = answer | (1 << bit)
        costs = [cost_to_cover(n, want) for n in numbers]
        total = sum(sorted(costs)[:k])
        ok = total <= budget
        if ok:
            answer = want
        shown = ", ".join(f"{c:2}" for c in costs)
        print(f"{want:2} = {want:05b}  {shown:21}  {total:12}  "
              f"{'yes' if ok else 'no'}")
    assert answer == best_and(numbers, budget, k)
    print(f"answer: {answer}")


def median():
    stream, low, high = RunningMedian(), [], []
    print("new  smaller half  larger half  median")
    for value in [5, 2, 9, 4]:
        stream.add(value)
        everything = sorted([*low, *high, value])
        half = (len(everything) + 1) // 2
        low, high = everything[:half], everything[half:]
        assert sorted(-x for x in stream._low) == low
        assert sorted(stream._high) == high
        print(f"{value:3}  {str(low):12}  {str(high):11}  "
              f"{stream.median():g}")


def tree():
    battery, app = Node("Change the battery"), Node("Update the app")
    screen = Node("Is the screen dark?", battery, app)
    cable = Node("Is the cable in?", Node("Send it back"), Node("Plug it in"))
    root = Node("Does it start?", screen, cable)

    def show(node, side, level):
        if node is None:
            return None
        lines.append(None)
        at = len(lines) - 1
        in_yes = show(node.yes, "yes: ", level + 1)
        in_no = show(node.no, "no: ", level + 1)
        if node is battery or node is app:
            back, why = node, "one of the two"
        elif in_yes and in_no:
            back, why = node, "one on each side"
        else:
            back = in_yes or in_no
            why = "passes it up" if back else "nothing here"
        name = f"{'  ' * level}{side}{node.text}"
        found = back.text if back else None
        lines[at] = f"{name:28}  returns {found} ({why})"
        return back

    lines = []
    result = show(root, "", 0)
    print("\n".join(lines))
    assert result is last_shared(root, battery, app) is screen


def sets():
    amounts, payment = [200, 300, 500, 100], 600
    found = []

    def go(start, missing, chosen):
        for i in range(start, len(amounts)):
            if amounts[i] <= missing:
                left = missing - amounts[i]
                now = chosen + [i]
                end = "  -> found" if left == 0 else ""
                print(f"{'  ' * len(chosen)}choose {amounts[i]}, "
                      f"missing {left}{end}")
                if left == 0:
                    found.append(now)
                else:
                    go(i + 1, left, now)
    go(0, payment, [])
    assert found == matching_sets(amounts, payment)


TRACES = [interests, stable_calls, free, rate, bits, prices, robot, route,
          waves, median, accounts, tree, sets, packs, typos, payment]

if __name__ == "__main__":
    for trace in TRACES:
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            trace()
        (HERE / f"out_alg_{trace.__name__}.txt").write_text(text.getvalue())
        print(f"--- {trace.__name__}\n{text.getvalue()}")
