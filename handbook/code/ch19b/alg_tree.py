"""Recursion on a binary tree of yes-no questions."""
from dataclasses import dataclass


# [region template]
@dataclass
class Node:
    text: str
    yes: "Node | None" = None
    no: "Node | None" = None


def depth(node: Node | None) -> int:
    if node is None:                     # 1. the empty tree
        return 0
    return 1 + max(depth(node.yes), depth(node.no))   # 2. use both answers
# [end template]


# [region solution]
def last_shared(node: Node | None, a: Node, b: Node) -> Node | None:
    """The lowest node that has both a and b below it, or is one of them."""
    if node is None or node is a or node is b:
        return node
    in_yes = last_shared(node.yes, a, b)
    in_no = last_shared(node.no, a, b)
    if in_yes is not None and in_no is not None:
        return node                      # one on each side: they split here
    return in_yes if in_yes is not None else in_no
# [end solution]


def count(node: Node | None, fits) -> int:
    if node is None:
        return 0
    return fits(node) + count(node.yes, fits) + count(node.no, fits)


def same(a: Node | None, b: Node | None) -> bool:
    if a is None or b is None:
        return a is b
    return a.text == b.text and same(a.yes, b.yes) and same(a.no, b.no)
