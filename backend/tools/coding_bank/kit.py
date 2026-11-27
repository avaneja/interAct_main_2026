"""Small helpers for writing Specs: random inputs, and tree/list values for the slow solutions."""

import random
from typing import Any

from app.coding.structures import ListNode, TreeNode, build_list, build_tree, list_values, tree_values

__all__ = [
    "ListNode", "TreeNode", "build_list", "build_tree", "list_values", "tree_values",
    "ints", "sorted_ints", "word", "words", "rand_tree", "rand_bst", "grid", "inorder", "nodes",
]


def ints(rng: random.Random, n_max: int, lo: int = -50, hi: int = 50, n_min: int = 0) -> list[int]:
    return [rng.randint(lo, hi) for _ in range(rng.randint(n_min, n_max))]


def sorted_ints(rng: random.Random, n_max: int, lo: int = -50, hi: int = 50, n_min: int = 0) -> list[int]:
    return sorted(ints(rng, n_max, lo, hi, n_min))


def word(rng: random.Random, n_max: int, alphabet: str = "abc", n_min: int = 0) -> str:
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(n_min, n_max)))


def words(rng: random.Random, count_max: int, n_max: int, alphabet: str = "abc", n_min: int = 1) -> list[str]:
    return [word(rng, n_max, alphabet, n_min) for _ in range(rng.randint(0, count_max))]


def rand_tree(rng: random.Random, n_max: int, lo: int = -20, hi: int = 20, n_min: int = 0) -> list[Any]:
    """A random binary tree's level order (as the bank stores trees)."""
    n = rng.randint(n_min, n_max)
    if n == 0:
        return []
    root = TreeNode(rng.randint(lo, hi))
    nodes_ = [root]
    for _ in range(n - 1):
        while True:
            parent = rng.choice(nodes_)
            side = rng.choice(("left", "right"))
            if getattr(parent, side) is None:
                child = TreeNode(rng.randint(lo, hi))
                setattr(parent, side, child)
                nodes_.append(child)
                break
    return tree_values(root)


def rand_bst(rng: random.Random, n_max: int, lo: int = 0, hi: int = 100, n_min: int = 0) -> list[Any]:
    """A random binary search tree with distinct values, as a level order."""
    values = rng.sample(range(lo, hi + 1), min(rng.randint(n_min, n_max), hi - lo + 1))
    root = None
    for value in values:
        if root is None:
            root = TreeNode(value)
            continue
        node = root
        while True:
            side = "left" if value < node.val else "right"
            if getattr(node, side) is None:
                setattr(node, side, TreeNode(value))
                break
            node = getattr(node, side)
    return tree_values(root)


def grid(rng: random.Random, rows_max: int, cols_max: int, cells: str, rows_min: int = 1, cols_min: int = 1) -> list[str]:
    rows, cols = rng.randint(rows_min, rows_max), rng.randint(cols_min, cols_max)
    return ["".join(rng.choice(cells) for _ in range(cols)) for _ in range(rows)]


def inorder(root: TreeNode | None) -> list[Any]:
    return inorder(root.left) + [root.val] + inorder(root.right) if root else []


def nodes(root: TreeNode | None) -> list[TreeNode]:
    """Every node, in level order."""
    out, queue = [], [root] if root else []
    while queue:
        node = queue.pop(0)
        out.append(node)
        queue += [child for child in (node.left, node.right) if child]
    return out
