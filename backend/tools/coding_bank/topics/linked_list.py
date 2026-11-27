"""Linked lists. Slow solutions work on plain Python lists, so they share no pointer logic."""

import heapq
from collections import OrderedDict

from tools.coding_bank.kit import ListNode, build_list, ints, list_values, sorted_ints
from tools.coding_bank.spec import Spec, ex

T = "linked list"
LL = ("linked_list",)


def _vals(head):
    return list_values(head)


# Beginner


def reverse_list(head):
    prev = None
    while head:
        head.next, prev, head = prev, head, head.next
    return prev


def middle_node(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    return slow


def merge_two(a, b):
    dummy = tail = ListNode()
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next


def remove_value(head, val):
    dummy = ListNode(0, head)
    node = dummy
    while node.next:
        if node.next.val == val:
            node.next = node.next.next
        else:
            node = node.next
    return dummy.next


def dedupe_sorted(head):
    node = head
    while node and node.next:
        if node.next.val == node.val:
            node.next = node.next.next
        else:
            node = node.next
    return head


# Intermediate


def remove_nth_from_end(head, n):
    dummy = ListNode(0, head)
    fast = slow = dummy
    for _ in range(n):
        fast = fast.next
    while fast.next:
        fast, slow = fast.next, slow.next
    slow.next = slow.next.next
    return dummy.next


def is_palindrome_list(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    second = reverse_list(slow)
    while second:
        if second.val != head.val:
            return False
        second, head = second.next, head.next
    return True


def add_two_numbers(a, b):
    dummy = tail = ListNode()
    carry = 0
    while a or b or carry:
        total = carry + (a.val if a else 0) + (b.val if b else 0)
        carry, digit = divmod(total, 10)
        tail.next = ListNode(digit)
        tail = tail.next
        a, b = a.next if a else None, b.next if b else None
    return dummy.next


def odd_even_list(head):
    if not head:
        return None
    odd, even = head, head.next
    even_head = even
    while even and even.next:
        odd.next = even.next
        odd = odd.next
        even.next = odd.next
        even = even.next
    odd.next = even_head
    return head


def rotate_right(head, k):
    if not head:
        return None
    length, tail = 1, head
    while tail.next:
        tail, length = tail.next, length + 1
    k %= length
    if k == 0:
        return head
    tail.next = head
    for _ in range(length - k):
        tail = tail.next
    head, tail.next = tail.next, None
    return head


# Advanced


def reverse_k_group(head, k):
    dummy = ListNode(0, head)
    before = dummy
    while True:
        probe = before
        for _ in range(k):
            probe = probe.next
            if probe is None:
                return dummy.next
        first, prev, node = before.next, probe.next, before.next
        for _ in range(k):
            node.next, prev, node = prev, node, node.next
        before.next, before = prev, first


def merge_k_lists(lists):
    heap = [(node.val, i, node) for i, node in enumerate(lists) if node]
    heapq.heapify(heap)
    dummy = tail = ListNode()
    while heap:
        _, i, node = heapq.heappop(heap)
        tail.next, tail = node, node
        if node.next:
            heapq.heappush(heap, (node.next.val, i, node.next))
    return dummy.next


def reorder_list(head):
    if not head or not head.next:
        return head
    slow = fast = head
    while fast.next and fast.next.next:
        slow, fast = slow.next, fast.next.next
    second, slow.next = reverse_list(slow.next), None
    first = head
    while second:
        first.next, second.next, first, second = second, first.next, first.next, second.next
    return head


def sort_list(head):
    if not head or not head.next:
        return head
    slow, fast = head, head.next
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    second, slow.next = slow.next, None
    return merge_two(sort_list(head), sort_list(second))


class LRUCache:
    def __init__(self, capacity):
        self.capacity, self.items = capacity, OrderedDict()

    def get(self, key):
        if key not in self.items:
            return -1
        self.items.move_to_end(key)
        return self.items[key]

    def put(self, key, value):
        self.items[key] = value
        self.items.move_to_end(key)
        if len(self.items) > self.capacity:
            self.items.popitem(last=False)


class SlowLRU:
    """A plain list of [key, value], least recently used first."""

    def __init__(self, capacity):
        self.capacity, self.items = capacity, []

    def _take(self, key):
        for i, (k, v) in enumerate(self.items):
            if k == key:
                return self.items.pop(i)
        return None

    def get(self, key):
        found = self._take(key)
        if found is None:
            return -1
        self.items.append(found)
        return found[1]

    def put(self, key, value):
        self._take(key)
        self.items.append([key, value])
        if len(self.items) > self.capacity:
            self.items.pop(0)


def _lru_ops(rng):
    ops, args = ["LRUCache"], [[rng.randint(1, 4)]]
    for _ in range(rng.randint(1, 30)):
        if rng.random() < 0.5:
            ops.append("get")
            args.append([rng.randint(1, 6)])
        else:
            ops.append("put")
            args.append([rng.randint(1, 6), rng.randint(0, 99)])
    return [ops, args]


def _digits(rng):
    n = rng.randint(1, 8)
    digits = [rng.randint(0, 9) for _ in range(n)]
    if digits[-1] == 0 and n > 1:
        digits[-1] = rng.randint(1, 9)
    return digits


def _number(digits):
    return int("".join(map(str, reversed(digits))))


_BIG = list(range(1, 3001))

SPECS = [
    Spec(
        id="reverse-linked-list", title="Reverse a Linked List", difficulty="beginner", topic="linked-list",
        tags=(T, "pointers"), function="reverse_list", params=("head",), types=LL, returns="linked_list",
        statement="Reverse the linked list starting at `head` and return the new head.",
        constraints=("0 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 3, 4, 5]], [5, 4, 3, 2, 1]), ex([[]], [])),
        tests=([[7]], [[1, 2]], [[3, 3, 1]], [_BIG]),
        solve=reverse_list, brute=lambda head: build_list(_vals(head)[::-1]), gen=lambda r: [ints(r, 12)],
    ),
    Spec(
        id="middle-of-list", title="Middle of a Linked List", difficulty="beginner", topic="linked-list",
        tags=(T, "two pointers"), function="middle_node", params=("head",), types=LL, returns="linked_list",
        statement=(
            "Return the middle node of the list (the rest of the list from there). With two middle nodes, "
            "return the second one. Try to do it in one pass."
        ),
        constraints=("1 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 3, 4, 5]], [3, 4, 5]), ex([[1, 2, 3, 4, 5, 6]], [4, 5, 6], "The middles are 3 and 4; return 4.")),
        tests=([[1]], [[1, 2]], [[9, 8, 7]], [_BIG]),
        solve=middle_node, brute=lambda head: build_list(_vals(head)[len(_vals(head)) // 2:]),
        gen=lambda r: [ints(r, 12, n_min=1)],
    ),
    Spec(
        id="merge-two-sorted-lists", title="Merge Two Sorted Lists", difficulty="beginner", topic="linked-list",
        tags=(T, "merge"), function="merge_two", params=("a", "b"), types=LL * 2, returns="linked_list",
        statement="`a` and `b` are sorted in increasing order. Splice their nodes into one sorted list and return its head.",
        constraints=("0 ≤ nodes in each list ≤ 3,000",),
        examples=(ex([[1, 2, 4], [1, 3, 4]], [1, 1, 2, 3, 4, 4]), ex([[], [0]], [0])),
        tests=([[], []], [[5], [1, 2, 3]], [[-3, 0, 0], [-3, 2]], [_BIG[::2], _BIG[1::2]]),
        solve=merge_two, brute=lambda a, b: build_list(sorted(_vals(a) + _vals(b))),
        gen=lambda r: [sorted_ints(r, 8), sorted_ints(r, 8)],
    ),
    Spec(
        id="remove-matching-nodes", title="Remove Nodes With a Value", difficulty="beginner", topic="linked-list",
        tags=(T,), function="remove_value", params=("head", "val"), types=("linked_list", None), returns="linked_list",
        statement="Remove every node whose value equals `val` and return the head of the list that is left.",
        constraints=("0 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 6, 3, 4, 5, 6], 6], [1, 2, 3, 4, 5]), ex([[7, 7, 7], 7], [])),
        tests=([[], 1], [[1], 2], [[2, 1, 2], 2], [[i % 3 for i in range(3000)], 0]),
        solve=remove_value, brute=lambda head, val: build_list([v for v in _vals(head) if v != val]),
        gen=lambda r: [ints(r, 12, 0, 3), r.randint(0, 3)],
    ),
    Spec(
        id="dedupe-sorted-list", title="Remove Duplicates From a Sorted List", difficulty="beginner", topic="linked-list",
        tags=(T,), function="dedupe_sorted", params=("head",), types=LL, returns="linked_list",
        statement="The list is sorted. Delete repeated values so each value appears once, and return the head.",
        constraints=("0 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 1, 2, 3, 3]], [1, 2, 3]),),
        tests=([[]], [[4]], [[2, 2, 2]], [sorted(i // 3 for i in range(3000))]),
        solve=dedupe_sorted, brute=lambda head: build_list(sorted(set(_vals(head)))),
        gen=lambda r: [sorted_ints(r, 12, 0, 5)],
    ),
    Spec(
        id="remove-nth-from-end", title="Remove the N-th Node From the End", difficulty="intermediate", topic="linked-list",
        tags=(T, "two pointers"), function="remove_nth_from_end", params=("head", "n"), types=("linked_list", None),
        returns="linked_list",
        statement="Remove the `n`-th node counting from the end of the list (n = 1 is the last node). Aim for one pass.",
        constraints=("1 ≤ n ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 3, 4, 5], 2], [1, 2, 3, 5]), ex([[1], 1], [])),
        tests=([[1, 2], 1], [[1, 2], 2], [[5, 6, 7], 3], [_BIG, 1500]),
        solve=remove_nth_from_end,
        brute=lambda head, n: build_list(_vals(head)[: len(_vals(head)) - n] + _vals(head)[len(_vals(head)) - n + 1:]),
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 10, n_min=1)),
    ),
    Spec(
        id="palindrome-list", title="Is the List a Palindrome?", difficulty="intermediate", topic="linked-list",
        tags=(T, "two pointers"), function="is_palindrome_list", params=("head",), types=LL,
        statement="Return true if the list's values read the same forwards and backwards. Try O(n) time and O(1) extra space.",
        constraints=("1 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 2, 1]], True), ex([[1, 2]], False)),
        tests=([[1]], [[1, 0, 1]], [[1, 2, 3, 1]], [_BIG + _BIG[::-1]]),
        solve=is_palindrome_list, brute=lambda head: _vals(head) == _vals(head)[::-1],
        gen=lambda r: (lambda v: [v + v[::-1][r.randint(0, 1):] if r.random() < 0.5 else v])(ints(r, 6, 0, 2, n_min=1)),
    ),
    Spec(
        id="add-two-numbers", title="Add Two Numbers Stored as Lists", difficulty="intermediate", topic="linked-list",
        tags=(T, "math"), function="add_two_numbers", params=("a", "b"), types=LL * 2, returns="linked_list",
        statement=(
            "Two non-negative integers are stored as linked lists of digits, least significant digit first "
            "(342 is 2 → 4 → 3). Return their sum as a list in the same form."
        ),
        constraints=("1 ≤ digits in each list ≤ 100", "no leading zeros except the number 0 itself"),
        examples=(ex([[2, 4, 3], [5, 6, 4]], [7, 0, 8], "342 + 465 = 807."), ex([[9, 9, 9], [1]], [0, 0, 0, 1])),
        tests=([[0], [0]], [[5], [5]], [[1, 8], [0]], [[9] * 100, [1]]),
        solve=add_two_numbers,
        brute=lambda a, b: build_list([int(d) for d in reversed(str(_number(_vals(a)) + _number(_vals(b))))]),
        gen=lambda r: [_digits(r), _digits(r)],
    ),
    Spec(
        id="odd-even-list", title="Odd Positions First", difficulty="intermediate", topic="linked-list",
        tags=(T,), function="odd_even_list", params=("head",), types=LL, returns="linked_list",
        statement=(
            "Reorder the list so the nodes at odd positions (1st, 3rd, ...) come first, then those at even "
            "positions, each group keeping its order. Use O(1) extra space."
        ),
        constraints=("0 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 3, 4, 5]], [1, 3, 5, 2, 4]), ex([[2, 1, 3, 5, 6, 4, 7]], [2, 3, 6, 7, 1, 5, 4])),
        tests=([[]], [[1]], [[1, 2]], [_BIG]),
        solve=odd_even_list, brute=lambda head: build_list(_vals(head)[::2] + _vals(head)[1::2]),
        gen=lambda r: [ints(r, 12)],
    ),
    Spec(
        id="rotate-list", title="Rotate a List to the Right", difficulty="intermediate", topic="linked-list",
        tags=(T,), function="rotate_right", params=("head", "k"), types=("linked_list", None), returns="linked_list",
        statement="Rotate the list to the right by `k` places: the last k nodes move to the front, in order.",
        constraints=("0 ≤ number of nodes ≤ 5,000", "0 ≤ k ≤ 2 × 10^9"),
        examples=(ex([[1, 2, 3, 4, 5], 2], [4, 5, 1, 2, 3]), ex([[0, 1, 2], 4], [2, 0, 1], "Rotating 4 times is rotating once.")),
        tests=([[], 3], [[1], 99], [[1, 2], 2], [_BIG, 2_000_000_000]),
        solve=rotate_right,
        brute=lambda head, k: build_list(
            (lambda v: v[len(v) - k % len(v):] + v[: len(v) - k % len(v)] if v else [])(_vals(head))
        ),
        gen=lambda r: [ints(r, 8), r.randint(0, 20)],
    ),
    Spec(
        id="reverse-in-groups", title="Reverse Nodes in Groups of K", difficulty="advanced", topic="linked-list",
        tags=(T, "pointers"), function="reverse_k_group", params=("head", "k"), types=("linked_list", None),
        returns="linked_list",
        statement=(
            "Reverse the nodes of the list `k` at a time. A last group with fewer than k nodes stays as it is. "
            "Change the links, not the values, and use O(1) extra space."
        ),
        constraints=("1 ≤ k ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 3, 4, 5], 2], [2, 1, 4, 3, 5]), ex([[1, 2, 3, 4, 5], 3], [3, 2, 1, 4, 5])),
        tests=([[1], 1], [[1, 2], 2], [[1, 2, 3], 1], [_BIG, 7]),
        solve=reverse_k_group,
        brute=lambda head, k: build_list(
            (lambda v: sum((v[i:i + k][::-1] if len(v[i:i + k]) == k else v[i:i + k] for i in range(0, len(v), k)), []))(_vals(head))
        ),
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 12, n_min=1)),
    ),
    Spec(
        id="merge-k-sorted-lists", title="Merge K Sorted Lists", difficulty="advanced", topic="linked-list",
        tags=(T, "heap", "divide and conquer"), function="merge_k_lists", params=("lists",), types=("linked_lists",),
        returns="linked_list",
        statement=(
            "A food-delivery platform keeps one sorted list of order times per restaurant. `lists` holds k such "
            "linked lists, each sorted in increasing order. Merge them into one sorted list. Aim for O(N log k)."
        ),
        constraints=("0 ≤ k ≤ 500", "0 ≤ total nodes ≤ 10,000"),
        examples=(ex([[[1, 4, 5], [1, 3, 4], [2, 6]]], [1, 1, 2, 3, 4, 4, 5, 6]), ex([[]], []), ex([[[]]], [])),
        tests=([[[1], []]], [[[5], [1], [3]]], [[[-1, 0], [-2], [-1, 7]]], [[list(range(i, 4000, 200)) for i in range(200)]]),
        solve=merge_k_lists, brute=lambda lists: build_list(sorted(v for node in lists for v in _vals(node))),
        gen=lambda r: [[sorted_ints(r, 5) for _ in range(r.randint(0, 5))]],
    ),
    Spec(
        id="reorder-list", title="Fold a List", difficulty="advanced", topic="linked-list",
        tags=(T, "two pointers"), function="reorder_list", params=("head",), types=LL, returns="linked_list",
        statement=(
            "Reorder the list L0 → L1 → … → Ln into L0 → Ln → L1 → Ln-1 → L2 → … by relinking nodes, and "
            "return the head. Use O(1) extra space."
        ),
        constraints=("1 ≤ number of nodes ≤ 5,000",),
        examples=(ex([[1, 2, 3, 4]], [1, 4, 2, 3]), ex([[1, 2, 3, 4, 5]], [1, 5, 2, 4, 3])),
        tests=([[1]], [[1, 2]], [[1, 2, 3]], [_BIG]),
        solve=reorder_list,
        brute=lambda head: build_list(
            (lambda v: [v[j] for i in range((len(v) + 1) // 2) for j in ((i, len(v) - 1 - i) if i != len(v) - 1 - i else (i,))])(_vals(head))
        ),
        gen=lambda r: [ints(r, 12, n_min=1)],
    ),
    Spec(
        id="sort-linked-list", title="Sort a Linked List", difficulty="advanced", topic="linked-list",
        tags=(T, "sorting", "divide and conquer"), function="sort_list", params=("head",), types=LL,
        returns="linked_list",
        statement="Sort the list in increasing order in O(n log n) time, without copying it into an array.",
        constraints=("0 ≤ number of nodes ≤ 10,000",),
        examples=(ex([[4, 2, 1, 3]], [1, 2, 3, 4]), ex([[-1, 5, 3, 4, 0]], [-1, 0, 3, 4, 5])),
        tests=([[]], [[1]], [[2, 2, 1]], [[(i * 7919) % 10007 for i in range(5000)]]),
        solve=sort_list, brute=lambda head: build_list(sorted(_vals(head))), gen=lambda r: [ints(r, 15)],
    ),
    Spec(
        id="lru-cache", title="LRU Cache", difficulty="advanced", topic="linked-list",
        tags=(T, "hashing", "design"), kind="design", function="LRUCache", params=("capacity",),
        methods=(("get", ("key",)), ("put", ("key", "value"))),
        statement=(
            "A delivery app caches restaurant menus. Design a cache that holds at most `capacity` entries. "
            "`get(key)` returns the value, or -1 if the key is not there. `put(key, value)` adds or updates an "
            "entry; when the cache is over capacity it drops the least recently used entry (both get and put "
            "count as a use). Both methods should take O(1) time on average."
        ),
        constraints=("1 ≤ capacity ≤ 3,000", "up to 20,000 calls"),
        examples=(
            ex(
                [["LRUCache", "put", "put", "get", "put", "get", "put", "get", "get", "get"],
                 [[2], [1, 1], [2, 2], [1], [3, 3], [2], [4, 4], [1], [3], [4]]],
                [None, None, None, 1, None, -1, None, -1, 3, 4],
                "Putting 3 drops key 2 (used least recently); putting 4 drops key 1.",
            ),
        ),
        tests=(
            [["LRUCache", "get"], [[1], [5]]],
            [["LRUCache", "put", "put", "get"], [[1], [1, 1], [2, 2], [1]]],
            [["LRUCache", "put", "put", "put", "get"], [[2], [1, 1], [1, 5], [2, 2], [1]]],
            [["LRUCache"] + ["put", "get"] * 3000, [[100]] + [a for i in range(3000) for a in ([i % 150, i], [(i * 7) % 150])]],
        ),
        solve=LRUCache, brute=SlowLRU, gen=_lru_ops,
    ),
]
