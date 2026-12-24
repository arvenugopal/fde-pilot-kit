import random

from alg_tree import Node, count, depth, last_shared, same


def random_tree(rng, size):
    nodes = [Node("0")]
    free = [(nodes[0], "yes"), (nodes[0], "no")]
    for i in range(1, size):
        parent, side = free.pop(rng.randrange(len(free)))
        child = Node(str(i % 3))                 # texts are not unique
        setattr(parent, side, child)
        nodes.append(child)
        free += [(child, "yes"), (child, "no")]
    return nodes


def paths(root):
    """Slow: the full way from the root to every node."""
    todo, result = [[root]], []
    while todo:
        way = todo.pop()
        result.append(way)
        todo += [way + [child] for child in (way[-1].yes, way[-1].no)
                 if child is not None]
    return result


def test_examples():
    a, b, c = Node("battery"), Node("app"), Node("cable")
    screen = Node("dark?", a, b)
    root = Node("starts?", screen, c)
    assert last_shared(root, a, b) is screen
    assert last_shared(root, a, c) is root
    assert last_shared(root, screen, b) is screen     # b is below screen
    assert last_shared(root, a, a) is a
    assert last_shared(None, a, b) is None
    assert (depth(None), depth(a), depth(root)) == (0, 1, 3)
    assert not same(root, screen) and same(None, None)


def test_random():
    for seed in range(600):
        rng = random.Random(seed)
        nodes = random_tree(rng, rng.randint(1, 14))
        ways = paths(nodes[0])
        assert len(ways) == len(nodes)
        assert depth(nodes[0]) == max(map(len, ways))
        assert count(nodes[0], lambda n: n.text == "1") == sum(
            way[-1].text == "1" for way in ways)
        first, second = rng.choice(ways), rng.choice(ways)
        shared = [x for x, y in zip(first, second) if x is y]
        assert last_shared(nodes[0], first[-1], second[-1]) is shared[-1]
        again = random.Random(seed)      # the same seed, the same tree
        other = random_tree(again, again.randint(1, 14))[0]
        assert same(nodes[0], other)
        other.text = "changed"
        assert not same(nodes[0], other)
