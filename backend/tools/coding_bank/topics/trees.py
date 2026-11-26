"""Binary trees and binary search trees."""

import itertools
from collections import defaultdict, deque

from tools.coding_bank.kit import TreeNode, build_tree, inorder, nodes, rand_bst, rand_tree, tree_values
from tools.coding_bank.spec import Spec, ex

T = "trees"
TREE = ("tree",)


def _distinct_tree(rng, n_max, n_min=0):
    """A random tree whose values are all different (for problems that name nodes by value)."""
    root = build_tree(rand_tree(rng, n_max, n_min=n_min))
    labels = rng.sample(range(1, 200), len(nodes(root)))
    for node, label in zip(nodes(root), labels):
        node.val = label
    return tree_values(root)


def _preorder(root):
    return [root.val] + _preorder(root.left) + _preorder(root.right) if root else []


def _mirror(root):
    return TreeNode(root.val, _mirror(root.right), _mirror(root.left)) if root else None


def _paths(root):
    """Every root-to-leaf path, as lists of values."""
    if root is None:
        return []
    if not root.left and not root.right:
        return [[root.val]]
    return [[root.val] + p for child in (root.left, root.right) for p in _paths(child)]


def _path_to(root, value):
    if root is None:
        return None
    if root.val == value:
        return [root.val]
    for child in (root.left, root.right):
        found = _path_to(child, value)
        if found:
            return [root.val] + found
    return None


def _slow_lca(root, p, q):
    a, b = _path_to(root, p), _path_to(root, q)
    return [x for x, y in zip(a, b) if x == y][-1]


# Beginner


def max_depth(root):
    return 1 + max(max_depth(root.left), max_depth(root.right)) if root else 0


def slow_depth(root):
    depth, level = 0, [root] if root else []
    while level:
        depth += 1
        level = [c for n in level for c in (n.left, n.right) if c]
    return depth


def invert_tree(root):
    if root:
        root.left, root.right = invert_tree(root.right), invert_tree(root.left)
    return root


def same_tree(p, q):
    if not p or not q:
        return p is q
    return p.val == q.val and same_tree(p.left, q.left) and same_tree(p.right, q.right)


def has_path_sum(root, target):
    if not root:
        return False
    if not root.left and not root.right:
        return root.val == target
    return has_path_sum(root.left, target - root.val) or has_path_sum(root.right, target - root.val)


def is_symmetric(root):
    def mirror(a, b):
        if not a or not b:
            return a is b
        return a.val == b.val and mirror(a.left, b.right) and mirror(a.right, b.left)

    return mirror(root, root)


# Intermediate


def level_order(root):
    out, queue = [], deque([root] if root else [])
    while queue:
        out.append([])
        for _ in range(len(queue)):
            node = queue.popleft()
            out[-1].append(node.val)
            queue.extend(child for child in (node.left, node.right) if child)
    return out


def slow_levels(root):
    rows = defaultdict(list)

    def walk(node, depth):
        if node:
            rows[depth].append(node.val)
            walk(node.left, depth + 1)
            walk(node.right, depth + 1)

    walk(root, 0)
    return [rows[d] for d in sorted(rows)]


def is_valid_bst(root):
    def check(node, low, high):
        if not node:
            return True
        if not (low < node.val < high):
            return False
        return check(node.left, low, node.val) and check(node.right, node.val, high)

    return check(root, float("-inf"), float("inf"))


def lca_bst(root, p, q):
    node = root
    while node:
        if p < node.val and q < node.val:
            node = node.left
        elif p > node.val and q > node.val:
            node = node.right
        else:
            return node.val
    return None


def right_side_view(root):
    return [level[-1] for level in level_order(root)]


def kth_smallest(root, k):
    stack, node = [], root
    while True:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.val
        node = node.right


# Advanced


def max_path_sum(root):
    best = float("-inf")

    def gain(node):
        nonlocal best
        if not node:
            return 0
        left, right = max(gain(node.left), 0), max(gain(node.right), 0)
        best = max(best, node.val + left + right)
        return node.val + max(left, right)

    gain(root)
    return best


def slow_max_path(root):
    everyone = nodes(root)
    parent, depth = {id(root): None}, {id(root): 0}
    for node in everyone:
        for child in (node.left, node.right):
            if child:
                parent[id(child)], depth[id(child)] = node, depth[id(node)] + 1
    best = float("-inf")
    for u, v in itertools.combinations_with_replacement(everyone, 2):
        total, a, b = 0, u, v
        while a is not b:
            if depth[id(a)] >= depth[id(b)]:
                total, a = total + a.val, parent[id(a)]
            else:
                total, b = total + b.val, parent[id(b)]
        best = max(best, total + a.val)
    return best


def build_tree_from(preorder, inorder_):
    where = {value: i for i, value in enumerate(inorder_)}
    values = iter(preorder)

    def make(lo, hi):
        if lo > hi:
            return None
        value = next(values)
        node = TreeNode(value)
        node.left = make(lo, where[value] - 1)
        node.right = make(where[value] + 1, hi)
        return node

    return make(0, len(inorder_) - 1)


def slow_build(preorder, inorder_):
    if not preorder:
        return None
    root = preorder[0]
    split = inorder_.index(root)
    return TreeNode(
        root,
        slow_build(preorder[1:split + 1], inorder_[:split]),
        slow_build(preorder[split + 1:], inorder_[split + 1:]),
    )


def _traversals(rng):
    root = build_tree(_distinct_tree(rng, 12))
    return [_preorder(root), inorder(root)]


def min_cameras(root):
    count = 0

    # 0: not covered, 1: covered without a camera, 2: has a camera.
    def walk(node):
        nonlocal count
        if not node:
            return 1
        left, right = walk(node.left), walk(node.right)
        if left == 0 or right == 0:
            count += 1
            return 2
        return 1 if left == 2 or right == 2 else 0

    top = walk(root)  # Walk first: it updates count.
    return count + (top == 0)


def slow_cameras(root):
    everyone = nodes(root)
    near = {}
    for node in everyone:
        near.setdefault(id(node), {id(node)})
        for child in (node.left, node.right):
            if child:
                near[id(node)].add(id(child))
                near.setdefault(id(child), {id(child)}).add(id(node))
    for size in range(1, len(everyone) + 1):
        for chosen in itertools.combinations(everyone, size):
            covered = set().union(*(near[id(c)] for c in chosen))
            if len(covered) == len(everyone):
                return size
    return 0


def lowest_common_ancestor(root, p, q):
    def walk(node):
        if not node or node.val in (p, q):
            return node
        left, right = walk(node.left), walk(node.right)
        return node if left and right else left or right

    return walk(root).val


def _two_values(tree):
    values = [n.val for n in nodes(build_tree(tree))]
    return values


def vertical_order(root):
    cells = []

    def walk(node, row, col):
        if node:
            cells.append((col, row, node.val))
            walk(node.left, row + 1, col - 1)
            walk(node.right, row + 1, col + 1)

    walk(root, 0, 0)
    columns = defaultdict(list)
    for col, row, value in sorted(cells):
        columns[col].append(value)
    return [columns[c] for c in sorted(columns)]


def slow_vertical(root):
    seen, queue = [], deque([(root, 0, 0)] if root else [])
    while queue:
        node, row, col = queue.popleft()
        seen.append((col, row, node.val))
        if node.left:
            queue.append((node.left, row + 1, col - 1))
        if node.right:
            queue.append((node.right, row + 1, col + 1))
    out = []
    for col in range(min(c for c, _, _ in seen), max(c for c, _, _ in seen) + 1):
        out.append([v for _, _, v in sorted((r, 0, v) for c, r, v in seen if c == col)])
    return out


def _bst_pair(rng):
    tree = rand_bst(rng, 12, n_min=2)
    values = [n.val for n in nodes(build_tree(tree))]
    p, q = rng.sample(values, 2)
    return [tree, p, q]


def _tree_pair(rng):
    tree = _distinct_tree(rng, 12, n_min=2)
    p, q = rng.sample(_two_values(tree), 2)
    return [tree, p, q]


def _symmetric_or_not(rng):
    half = build_tree(rand_tree(rng, 5, 0, 3))
    if rng.random() < 0.5:
        return [tree_values(TreeNode(1, half, _mirror(half)))]
    return [rand_tree(rng, 9, 0, 2)]


def _maybe_same(rng):
    a = rand_tree(rng, 7, 0, 2)
    return [a, list(a) if rng.random() < 0.5 else rand_tree(rng, 7, 0, 2)]


_PATH = [5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1]
# Deep enough to matter, shallow enough for a recursive solution in Python (limit about 1,000).
_DEEP = [1] + [v for i in range(2, 301) for v in (None, i)]  # A right-leaning chain of 300 nodes.
_FULL = list(range(1, 2048))  # A complete tree of 2,047 nodes.
_BIG_BST = tree_values(build_tree_from(
    *(lambda pre: (pre, sorted(pre)))(
        (lambda make: make(make, 1, 2047))(lambda self, lo, hi: [] if lo > hi else [(lo + hi) // 2] + self(self, lo, (lo + hi) // 2 - 1) + self(self, (lo + hi) // 2 + 1, hi))
    )
))

SPECS = [
    Spec(
        id="tree-max-depth", title="Maximum Depth of a Binary Tree", difficulty="beginner", topic="trees",
        tags=(T, "dfs"), function="max_depth", params=("root",), types=TREE,
        statement="Return the number of nodes on the longest path from the root down to a leaf (0 for an empty tree).",
        constraints=("0 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[3, 9, 20, None, None, 15, 7]], 3), ex([[1, None, 2]], 2)),
        tests=([[]], [[0]], [[1, 2, 3, 4]], [_DEEP]),
        solve=max_depth, brute=slow_depth, gen=lambda r: [rand_tree(r, 15)],
    ),
    Spec(
        id="invert-tree", title="Mirror a Binary Tree", difficulty="beginner", topic="trees",
        tags=(T, "recursion"), function="invert_tree", params=("root",), types=TREE, returns="tree",
        statement="Swap the left and right child of every node, so the tree becomes its mirror image, and return the root.",
        constraints=("0 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[4, 2, 7, 1, 3, 6, 9]], [4, 7, 2, 9, 6, 3, 1]), ex([[2, 1, 3]], [2, 3, 1])),
        tests=([[]], [[1]], [[1, 2]], [_FULL]),
        solve=invert_tree, brute=_mirror, gen=lambda r: [rand_tree(r, 15)],
    ),
    Spec(
        id="same-tree", title="Are Two Trees the Same?", difficulty="beginner", topic="trees",
        tags=(T, "recursion"), function="same_tree", params=("p", "q"), types=TREE * 2,
        statement="Return true if the two trees have the same shape and the same value in every position.",
        constraints=("0 ≤ nodes in each tree ≤ 5,000",),
        examples=(ex([[1, 2, 3], [1, 2, 3]], True), ex([[1, 2], [1, None, 2]], False, "Same values, different shape.")),
        tests=([[], []], [[1], []], [[1, 2, 1], [1, 1, 2]], [_FULL, _FULL]),
        solve=same_tree, brute=lambda p, q: tree_values(p) == tree_values(q), gen=_maybe_same,
    ),
    Spec(
        id="root-to-leaf-sum", title="Root-to-Leaf Path With a Sum", difficulty="beginner", topic="trees",
        tags=(T, "dfs"), function="has_path_sum", params=("root", "target"), types=("tree", None),
        statement=(
            "Return true if some path from the root down to a leaf (a node with no children) has values that "
            "add up to `target`. An empty tree has no paths."
        ),
        constraints=("0 ≤ number of nodes ≤ 5,000", "-1,000 ≤ values ≤ 1,000"),
        examples=(ex([_PATH, 22], True, "5 + 4 + 11 + 2 = 22."), ex([[1, 2, 3], 5], False)),
        tests=([[], 0], [[1, 2], 1], [[-2, None, -3], -5], [_DEEP, sum(range(1, 301))]),
        solve=has_path_sum, brute=lambda root, target: any(sum(p) == target for p in _paths(root)),
        gen=lambda r: [rand_tree(r, 10, -3, 3), r.randint(-6, 6)],
    ),
    Spec(
        id="symmetric-tree", title="Is the Tree Symmetric?", difficulty="beginner", topic="trees",
        tags=(T, "recursion"), function="is_symmetric", params=("root",), types=TREE,
        statement="Return true if the tree is a mirror image of itself around its centre.",
        constraints=("1 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 2, 3, 4, 4, 3]], True), ex([[1, 2, 2, None, 3, None, 3]], False)),
        tests=([[1]], [[1, 2]], [[1, 2, 2]], [[1, 2, 2, 3, None, None, 3]]),
        solve=is_symmetric, brute=lambda root: tree_values(root) == tree_values(_mirror(root)), gen=_symmetric_or_not,
    ),
    Spec(
        id="level-order", title="Level-Order Traversal", difficulty="intermediate", topic="trees",
        tags=(T, "bfs"), function="level_order", params=("root",), types=TREE,
        statement="Return the tree's values level by level, from the top, each level left to right.",
        constraints=("0 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[3, 9, 20, None, None, 15, 7]], [[3], [9, 20], [15, 7]]),),
        tests=([[]], [[1]], [[1, None, 2, None, 3]], [_FULL]),
        solve=level_order, brute=slow_levels, gen=lambda r: [rand_tree(r, 15)],
    ),
    Spec(
        id="validate-bst", title="Is It a Valid Binary Search Tree?", difficulty="intermediate", topic="trees",
        tags=(T, "binary search tree"), function="is_valid_bst", params=("root",), types=TREE,
        statement=(
            "Return true if the tree is a binary search tree: every value in a node's left subtree is smaller "
            "than the node's value, and every value in its right subtree is larger."
        ),
        constraints=("1 ≤ number of nodes ≤ 5,000",),
        examples=(
            ex([[2, 1, 3]], True),
            ex([[5, 1, 4, None, None, 3, 6]], False, "4 is in 5's right subtree but smaller than 5."),
        ),
        tests=([[1]], [[2, 2]], [[5, 4, 6, None, None, 3, 7]], [_BIG_BST]),
        solve=is_valid_bst, brute=lambda root: (lambda v: all(a < b for a, b in zip(v, v[1:])))(inorder(root)),
        gen=lambda r: [rand_bst(r, 10, n_min=1) if r.random() < 0.5 else rand_tree(r, 8, 0, 9, n_min=1)],
    ),
    Spec(
        id="bst-common-ancestor", title="Lowest Common Ancestor in a BST", difficulty="intermediate", topic="trees",
        tags=(T, "binary search tree"), function="lca_bst", params=("root", "p", "q"), types=("tree", None, None),
        statement=(
            "In a binary search tree with distinct values, return the value of the lowest node that has both "
            "`p` and `q` in its subtree (a node counts as being in its own subtree). Use the BST ordering."
        ),
        constraints=("2 ≤ number of nodes ≤ 5,000", "p and q are different values in the tree"),
        examples=(
            ex([[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8], 6),
            ex([[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4], 2, "2 is an ancestor of 4."),
        ),
        tests=([[2, 1], 2, 1], [[2, 1, 3], 1, 3], [[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 3, 5], [_BIG_BST, 1, 2047]),
        solve=lca_bst, brute=_slow_lca, gen=_bst_pair,
    ),
    Spec(
        id="right-side-view", title="What You See From the Right", difficulty="intermediate", topic="trees",
        tags=(T, "bfs"), function="right_side_view", params=("root",), types=TREE,
        statement="Standing to the right of the tree, return the values you can see, from top to bottom.",
        constraints=("0 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 3, None, 5, None, 4]], [1, 3, 4]), ex([[1, 2]], [1, 2], "Nothing hides 2 on its level.")),
        tests=([[]], [[1, None, 3]], [[1, 2, 3, 4]], [_FULL]),
        solve=right_side_view, brute=lambda root: [row[-1] for row in slow_levels(root)], gen=lambda r: [rand_tree(r, 15)],
    ),
    Spec(
        id="kth-smallest-in-bst", title="K-th Smallest Value in a BST", difficulty="intermediate", topic="trees",
        tags=(T, "binary search tree"), function="kth_smallest", params=("root", "k"), types=("tree", None),
        statement="Return the k-th smallest value (counting from 1) in a binary search tree.",
        constraints=("1 ≤ k ≤ number of nodes ≤ 5,000",),
        examples=(ex([[3, 1, 4, None, 2], 1], 1), ex([[5, 3, 6, 2, 4, None, None, 1], 3], 3)),
        tests=([[1], 1], [[2, 1, 3], 3], [[5, 3, 6, 2, 4, None, None, 1], 6], [_BIG_BST, 1000]),
        solve=kth_smallest, brute=lambda root, k: sorted(inorder(root))[k - 1],
        gen=lambda r: (lambda t: [t, r.randint(1, len([v for v in t if v is not None]))])(rand_bst(r, 12, n_min=1)),
    ),
    Spec(
        id="max-path-sum", title="Maximum Path Sum", difficulty="advanced", topic="trees",
        tags=(T, "dfs", "dynamic programming"), function="max_path_sum", params=("root",), types=TREE,
        statement=(
            "A path is a sequence of nodes where each pair of neighbours is joined by an edge; it need not pass "
            "through the root, and has at least one node. Return the largest sum of a path's values."
        ),
        constraints=("1 ≤ number of nodes ≤ 5,000", "-1,000 ≤ values ≤ 1,000"),
        examples=(ex([[1, 2, 3]], 6, "2 → 1 → 3."), ex([[-10, 9, 20, None, None, 15, 7]], 42, "15 → 20 → 7.")),
        tests=([[-3]], [[2, -1]], [[-1, -2, -3]], [_FULL]),
        solve=max_path_sum, brute=slow_max_path, gen=lambda r: [rand_tree(r, 9, -10, 10, n_min=1)],
    ),
    Spec(
        id="tree-from-traversals", title="Rebuild a Tree From Two Traversals", difficulty="advanced", topic="trees",
        tags=(T, "divide and conquer", "hashing"), function="build_tree", params=("preorder", "inorder"),
        returns="tree",
        statement=(
            "`preorder` and `inorder` are the pre-order and in-order traversals of a binary tree with distinct "
            "values. Rebuild the tree and return its root. Aim for O(n)."
        ),
        constraints=("1 ≤ number of nodes ≤ 3,000", "values are distinct"),
        examples=(ex([[3, 9, 20, 15, 7], [9, 3, 15, 20, 7]], [3, 9, 20, None, None, 15, 7]), ex([[-1], [-1]], [-1])),
        tests=([[1, 2], [2, 1]], [[1, 2], [1, 2]], [[1, 2, 3], [2, 1, 3]], [list(range(1, 401)), list(range(400, 0, -1))]),
        solve=build_tree_from, brute=slow_build, gen=_traversals,
    ),
    Spec(
        id="tree-cameras", title="Fewest Cameras to Watch a Tree", difficulty="advanced", topic="trees",
        tags=(T, "greedy", "dfs"), function="min_cameras", params=("root",), types=TREE,
        statement=(
            "A warehouse's sensor network is laid out as a binary tree (every value is 0). A camera on a node "
            "watches the node, its parent and its children. Return the fewest cameras that watch every node."
        ),
        constraints=("1 ≤ number of nodes ≤ 2,000", "every value is 0"),
        examples=(ex([[0, 0, None, 0, 0]], 1), ex([[0, 0, None, 0, None, 0, None, None, 0]], 2)),
        tests=([[0]], [[0, 0]], [[0, 0, 0]], [[0] * 2047]),
        solve=min_cameras, brute=slow_cameras, gen=lambda r: [rand_tree(r, 9, 0, 0, n_min=1)],
    ),
    Spec(
        id="common-ancestor", title="Lowest Common Ancestor in a Binary Tree", difficulty="advanced", topic="trees",
        tags=(T, "dfs"), function="lowest_common_ancestor", params=("root", "p", "q"), types=("tree", None, None),
        statement=(
            "In a binary tree (not a search tree) with distinct values, return the value of the lowest node that "
            "has both `p` and `q` in its subtree. A node counts as being in its own subtree."
        ),
        constraints=("2 ≤ number of nodes ≤ 5,000", "p and q are different values in the tree"),
        examples=(
            ex([[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1], 3),
            ex([[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4], 5),
        ),
        tests=([[1, 2], 1, 2], [[1, 2, 3], 2, 3], [[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 7, 8], [_FULL, 1024, 2047]),
        solve=lowest_common_ancestor, brute=_slow_lca, gen=_tree_pair,
    ),
    Spec(
        id="vertical-order", title="Vertical Order of a Tree", difficulty="advanced", topic="trees",
        tags=(T, "bfs", "sorting"), function="vertical_order", params=("root",), types=TREE,
        statement=(
            "Put the root in column 0; a left child is one column left of its parent, a right child one column "
            "right. Return the values column by column from left to right. Within a column, list them from the "
            "top row down, and values in the same row and column from smallest to largest."
        ),
        constraints=("1 ≤ number of nodes ≤ 3,000",),
        examples=(
            ex([[3, 9, 20, None, None, 15, 7]], [[9], [3, 15], [20], [7]]),
            ex([[1, 2, 3, 4, 5, 6, 7]], [[4], [2], [1, 5, 6], [3], [7]], "5 and 6 share a row and column."),
        ),
        tests=([[1]], [[1, 2]], [[1, None, 2, None, 3]], [_FULL]),
        solve=vertical_order, brute=slow_vertical, gen=lambda r: [rand_tree(r, 12, 0, 5, n_min=1)],
    ),
]
