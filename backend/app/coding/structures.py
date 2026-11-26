"""Trees and linked lists, as coding problems pass them: LeetCode-style node classes, built from and
turned back into plain lists. The browser harnesses (frontend/src/coding/runner.ts) do exactly the
same, in Python and JavaScript, so a value means the same thing everywhere.

- A binary tree is its level order with null for a missing child, trailing nulls dropped:
  [1, 2, 3, null, 4] is 1 with children 2 and 3, and 4 as the right child of 2.
- A linked list is its values in order: [1, 2, 3]; "linked_lists" is a list of them.
"""

from collections import deque
from typing import Any

MAX_NODES = 100_000  # A longer (or cyclic) list is reported as an error, not followed forever.


class TreeNode:
    def __init__(self, val: Any = 0, left: "TreeNode | None" = None, right: "TreeNode | None" = None):
        self.val = val
        self.left = left
        self.right = right


class ListNode:
    def __init__(self, val: Any = 0, next: "ListNode | None" = None):  # noqa: A002 - LeetCode's name.
        self.val = val
        self.next = next


def build_tree(values: list[Any] | None) -> TreeNode | None:
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = deque([root])
    index = 1
    while queue and index < len(values):
        node = queue.popleft()
        for side in ("left", "right"):
            if index < len(values) and values[index] is not None:
                child = TreeNode(values[index])
                setattr(node, side, child)
                queue.append(child)
            index += 1
    return root


def tree_values(root: TreeNode | None) -> list[Any]:
    out: list[Any] = []
    queue: deque[TreeNode | None] = deque([root])
    count = 0
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        count += 1
        if count > MAX_NODES:
            raise ValueError("the returned tree is too large")
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def build_list(values: list[Any] | None) -> ListNode | None:
    head = None
    for value in reversed(values or []):
        head = ListNode(value, head)
    return head


def list_values(head: ListNode | None) -> list[Any]:
    out = []
    while head is not None:
        out.append(head.val)
        if len(out) > MAX_NODES:
            raise ValueError("the returned list is too long, or has a cycle")
        head = head.next
    return out


def to_arg(value: Any, kind: str | None) -> Any:
    if kind == "linked_lists":
        return [build_list(item) for item in value]
    return build_tree(value) if kind == "tree" else build_list(value) if kind == "linked_list" else value


def from_result(value: Any, kind: str | None) -> Any:
    return tree_values(value) if kind == "tree" else list_values(value) if kind == "linked_list" else value


def normalise(value: Any, compare: str) -> Any:
    """A result in the form it is compared in: `any_order` ignores the order of the outer list;
    `any_order_nested` also ignores the order inside each inner list (subsets, groups)."""
    if compare == "exact" or not isinstance(value, list):
        return value
    import json

    items = value
    if compare == "any_order_nested":
        items = [sorted(item, key=lambda v: json.dumps(v, sort_keys=True)) if isinstance(item, list) else item for item in items]
    return sorted(items, key=lambda v: json.dumps(v, sort_keys=True))
