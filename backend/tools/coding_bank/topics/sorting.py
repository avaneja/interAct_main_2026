"""Sorting (more of them; the first one is in core.py)."""

import itertools
from bisect import bisect_left, bisect_right
from collections import Counter, deque
from functools import cmp_to_key

from tools.coding_bank.kit import ints, word
from tools.coding_bank.spec import Spec, ex

T = "sorting"


def evens_first(nums):
    return [n for n in nums if n % 2 == 0] + [n for n in nums if n % 2]


def height_checker(heights):
    return sum(a != b for a, b in zip(heights, sorted(heights)))


def relative_sort(arr1, arr2):
    rank = {v: i for i, v in enumerate(arr2)}
    return sorted(arr1, key=lambda v: (rank.get(v, len(arr2)), v))


def slow_relative(arr1, arr2):
    counts = Counter(arr1)
    out = []
    for v in arr2:
        out += [v] * counts.pop(v, 0)
    return out + sorted(v for v, c in counts.items() for _ in range(c))


def sort_people(names, heights):
    return [name for _, name in sorted(zip(heights, names), reverse=True)]


def closest_pairs(nums):
    nums = sorted(nums)
    gap = min(b - a for a, b in zip(nums, nums[1:]))
    return [[a, b] for a, b in zip(nums, nums[1:]) if b - a == gap]


def slow_pairs(nums):
    pairs = [sorted(p) for p in itertools.combinations(nums, 2)]
    gap = min(b - a for a, b in pairs)
    return sorted([a, b] for a, b in pairs if b - a == gap)


def merge_sort(nums):
    if len(nums) <= 1:
        return nums
    left, right = merge_sort(nums[: len(nums) // 2]), merge_sort(nums[len(nums) // 2:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:]


def largest_number(nums):
    words_ = sorted(map(str, nums), key=cmp_to_key(lambda a, b: (b + a > a + b) - (b + a < a + b)))
    return "".join(words_).lstrip("0") or "0"


def slow_largest(nums):
    return str(max(int("".join(map(str, p))) for p in itertools.permutations(nums)))


def h_index(citations):
    for i, c in enumerate(sorted(citations, reverse=True)):
        if c < i + 1:
            return i
    return len(citations)


def custom_order(order, s):
    rank = {c: i for i, c in enumerate(order)}
    inside = sorted((c for c in s if c in rank), key=rank.get)
    return "".join(inside) + "".join(c for c in s if c not in rank)


def slow_custom(order, s):
    return "".join(c * s.count(c) for c in order) + "".join(c for c in s if c not in order)


def reverse_pairs(nums):
    def sort(items):
        if len(items) <= 1:
            return items, 0
        left, a = sort(items[: len(items) // 2])
        right, b = sort(items[len(items) // 2:])
        count, j = a + b, 0
        for x in left:
            while j < len(right) and x > 2 * right[j]:
                j += 1
            count += j
        return sorted(left + right), count

    return sort(nums)[1]


def min_swaps(nums):
    where = {v: i for i, v in enumerate(sorted(nums))}
    seen, swaps = [False] * len(nums), 0
    for i in range(len(nums)):
        length, j = 0, i
        while not seen[j]:
            seen[j] = True
            j = where[nums[j]]
            length += 1
        swaps += max(0, length - 1)
    return swaps


def slow_swaps(nums):
    goal, start = tuple(sorted(nums)), tuple(nums)
    seen, queue = {start: 0}, deque([start])
    while queue:
        state = queue.popleft()
        if state == goal:
            return seen[state]
        for i, j in itertools.combinations(range(len(state)), 2):
            nxt = list(state)
            nxt[i], nxt[j] = nxt[j], nxt[i]
            nxt = tuple(nxt)
            if nxt not in seen:
                seen[nxt] = seen[state] + 1
                queue.append(nxt)
    return -1


def car_fleets(target, position, speed):
    fleets, slowest = 0, 0.0
    for p, s in sorted(zip(position, speed), reverse=True):
        time = (target - p) / s
        if time > slowest:
            fleets, slowest = fleets + 1, time
    return fleets


def slow_fleets(target, position, speed):
    """Simulate in small time steps... exactly: a car joins the fleet ahead if it would catch it before the target."""
    cars = sorted(zip(position, speed), reverse=True)
    arrival = [(target - p) / s for p, s in cars]
    fleets, i = 0, 0
    while i < len(cars):
        lead = arrival[i]
        j = i + 1
        while j < len(cars) and arrival[j] <= lead:
            j += 1
        fleets += 1
        i = j
    return fleets


def _cars(rng):
    target = rng.randint(5, 30)
    n = rng.randint(1, min(6, target))
    position = rng.sample(range(target), n)
    return [target, position, [rng.randint(1, 5) for _ in range(n)]]


def kth_pair_distance(nums, k):
    nums = sorted(nums)
    lo, hi = 0, nums[-1] - nums[0]
    while lo < hi:
        mid = (lo + hi) // 2
        count, left = 0, 0
        for right, value in enumerate(nums):
            while value - nums[left] > mid:
                left += 1
            count += right - left
        if count >= k:
            hi = mid
        else:
            lo = mid + 1
    return lo


def fair_pairs(nums, lower, upper):
    nums = sorted(nums)
    count = 0
    for i, n in enumerate(nums):
        count += bisect_right(nums, upper - n, i + 1) - bisect_left(nums, lower - n, i + 1)
    return count


_WAVE = [(i * 7919) % 10007 - 5000 for i in range(10000)]

SPECS = [
    Spec(
        id="evens-first", title="Even Numbers First", difficulty="beginner", topic="sorting",
        tags=(T, "two pointers"), function="evens_first", params=("nums",),
        statement="Return `nums` with all even values first and then all odd values, each group keeping its original order.",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[3, 1, 2, 4]], [2, 4, 3, 1]), ex([[0]], [0])),
        tests=([[1]], [[1, 3]], [[-2, -1, 0]], [_WAVE]),
        solve=evens_first, brute=lambda nums: sorted(nums, key=lambda n: n % 2), gen=lambda r: [ints(r, 9, n_min=1)],
    ),
    Spec(
        id="height-checker", title="How Many Are Out of Place?", difficulty="beginner", topic="sorting",
        tags=(T, "counting"), function="height_checker", params=("heights",),
        statement="Students should stand in increasing order of height. Return how many positions hold a different height from the sorted order.",
        constraints=("1 ≤ len(heights) ≤ 20,000", "1 ≤ heights[i] ≤ 100"),
        examples=(ex([[1, 1, 4, 2, 1, 3]], 3), ex([[5, 1, 2, 3, 4]], 5)),
        tests=([[1]], [[2, 1]], [[1, 2, 2]], [[v % 100 + 1 for v in _WAVE]]),
        solve=height_checker,
        brute=lambda h: sum(h[i] != (lambda c: [x for x in range(1, 101) for _ in range(c[x])])(Counter(h))[i] for i in range(len(h))),
        gen=lambda r: [ints(r, 9, 1, 5, n_min=1)],
    ),
    Spec(
        id="relative-sort", title="Sort by Another List's Order", difficulty="beginner", topic="sorting",
        tags=(T, "hashing", "counting"), function="relative_sort", params=("arr1", "arr2"),
        statement=(
            "`arr2` has distinct values, all in `arr1`. Sort `arr1` so values follow their order in `arr2`; values "
            "not in `arr2` go at the end in increasing order."
        ),
        constraints=("1 ≤ len(arr1), len(arr2) ≤ 1,000",),
        examples=(ex([[2, 3, 1, 3, 2, 4, 6, 7, 9, 2, 19], [2, 1, 4, 3, 9, 6]], [2, 2, 2, 1, 4, 3, 3, 9, 6, 7, 19]),
                  ex([[28, 6, 22, 8, 44, 17], [22, 28, 8, 6]], [22, 28, 8, 6, 17, 44])),
        tests=([[1], [1]], [[2, 1], [1]], [[5, 5, 3], [5]], [[v % 1000 for v in _WAVE[:1000]], list(range(999, 500, -1))]),
        solve=relative_sort, brute=slow_relative,
        gen=lambda r: (lambda a: [a, r.sample(sorted(set(a)), r.randint(1, len(set(a))))])(ints(r, 8, 0, 6, n_min=1)),
    ),
    Spec(
        id="sort-people", title="List Names by Height", difficulty="beginner", topic="sorting",
        tags=(T, "arrays"), function="sort_people", params=("names", "heights"),
        statement="`heights` are distinct; heights[i] is names[i]'s height. Return the names from tallest to shortest.",
        constraints=("1 ≤ n ≤ 1,000",),
        examples=(ex([["Mary", "John", "Emma"], [180, 165, 170]], ["Mary", "Emma", "John"]), ex([["Alice", "Bob", "Bob"], [155, 185, 150]], ["Bob", "Alice", "Bob"])),
        tests=([["A"], [1]], [["A", "B"], [1, 2]], [["X", "Y", "Z"], [3, 1, 2]], [[f"P{i}" for i in range(1000)], [(i * 7919) % 100003 for i in range(1000)]]),
        solve=sort_people, brute=lambda names, h: [names[i] for i in sorted(range(len(h)), key=lambda i: -h[i])],
        gen=lambda r: (lambda n: [[word(r, 3, "ab", n_min=1) for _ in range(n)], r.sample(range(100), n)])(r.randint(1, 6)),
    ),
    Spec(
        id="closest-pairs", title="Pairs With the Smallest Difference", difficulty="beginner", topic="sorting",
        tags=(T, "arrays"), function="closest_pairs", params=("nums",),
        statement="`nums` has distinct values. Return every pair [a, b] with a < b whose difference is the smallest of any pair, in increasing order of a.",
        constraints=("2 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[4, 2, 1, 3]], [[1, 2], [2, 3], [3, 4]]), ex([[1, 3, 6, 10, 15]], [[1, 3]])),
        tests=([[5, 1]], [[-1, 1, 3]], [[3, 8, -10, 23, 19, -4, -14, 27]], [list(dict.fromkeys(_WAVE))]),
        solve=closest_pairs, brute=slow_pairs, gen=lambda r: [r.sample(range(-20, 21), r.randint(2, 7))],
    ),
    Spec(
        id="merge-sort", title="Sort Without the Library", difficulty="intermediate", topic="sorting",
        tags=(T, "divide and conquer", "merge sort"), function="merge_sort", params=("nums",),
        statement="Sort `nums` increasingly in O(n log n) time without using a built-in sort, and return it.",
        constraints=("1 ≤ len(nums) ≤ 30,000",),
        examples=(ex([[5, 2, 3, 1]], [1, 2, 3, 5]), ex([[5, 1, 1, 2, 0, 0]], [0, 0, 1, 1, 2, 5])),
        tests=([[1]], [[2, 1]], [[3, 3, 3]], [_WAVE * 3]),
        solve=merge_sort, brute=sorted, gen=lambda r: [ints(r, 12, n_min=1)],
    ),
    Spec(
        id="largest-number", title="Arrange Numbers Into the Largest Number", difficulty="intermediate",
        topic="sorting", tags=(T, "strings", "greedy"), function="largest_number", params=("nums",),
        statement="Arrange the non-negative integers in `nums` so that written one after another they form the largest number. Return it as a string.",
        constraints=("1 ≤ len(nums) ≤ 100", "0 ≤ nums[i] ≤ 10^9"),
        examples=(ex([[10, 2]], "210"), ex([[3, 30, 34, 5, 9]], "9534330")),
        tests=([[0, 0]], [[1]], [[121, 12]], [[(i * 7919) % 1000 for i in range(100)]]),
        solve=largest_number, brute=slow_largest, brute_tests=False, gen=lambda r: [ints(r, 5, 0, 120, n_min=1)],
    ),
    Spec(
        id="h-index", title="A Researcher's H-Index", difficulty="intermediate", topic="sorting",
        tags=(T, "counting"), function="h_index", params=("citations",),
        statement="Return the largest h such that the researcher has at least h papers with at least h citations each.",
        constraints=("1 ≤ len(citations) ≤ 5,000",),
        examples=(ex([[3, 0, 6, 1, 5]], 3), ex([[1, 3, 1]], 1)),
        tests=([[0]], [[100]], [[2, 2]], [[v % 3000 for v in _WAVE[:5000]]]),
        solve=h_index, brute=lambda c: max(h for h in range(len(c) + 1) if sum(x >= h for x in c) >= h),
        gen=lambda r: [ints(r, 8, 0, 8, n_min=1)],
    ),
    Spec(
        id="custom-sort-string", title="Sort Letters in a Custom Order", difficulty="intermediate", topic="sorting",
        tags=(T, "hashing", "strings"), function="custom_order", params=("order", "s"),
        statement=(
            "`order` has distinct letters. Rearrange `s` so its letters that appear in `order` come first, in that "
            "order; then the other letters, in the order they appear in `s`."
        ),
        constraints=("1 ≤ len(order) ≤ 26", "1 ≤ len(s) ≤ 100,000"),
        examples=(ex(["cba", "abcd"], "cbad"), ex(["bcafg", "abcd"], "bcad")),
        tests=(["a", "b"], ["ab", "ba"], ["z", "zzz"], ["jihgfedcba", "".join("abcdefghijklm"[(i * i) % 13] for i in range(20000))]),
        solve=custom_order, brute=slow_custom,
        gen=lambda r: ["".join(r.sample("abcd", r.randint(1, 4))), word(r, 8, "abcde", n_min=1)],
    ),
    Spec(
        id="reverse-pairs", title="Count Pairs Where One Is Over Twice the Other", difficulty="advanced",
        topic="sorting", tags=(T, "merge sort", "divide and conquer"), function="reverse_pairs", params=("nums",),
        statement="Return how many pairs i < j have nums[i] > 2 × nums[j]. Aim for O(n log n).",
        constraints=("1 ≤ len(nums) ≤ 20,000", "-2^31 ≤ nums[i] ≤ 2^31 - 1"),
        examples=(ex([[1, 3, 2, 3, 1]], 2), ex([[2, 4, 3, 5, 1]], 3)),
        tests=([[1]], [[3, 1]], [[-5, -5]], [_WAVE * 2]),
        solve=reverse_pairs, brute=lambda nums: sum(a > 2 * b for a, b in itertools.combinations(nums, 2)),
        gen=lambda r: [ints(r, 9, -6, 6, n_min=1)],
    ),
    Spec(
        id="min-swaps-to-sort", title="Fewest Swaps to Sort", difficulty="advanced", topic="sorting",
        tags=(T, "graphs", "cycles"), function="min_swaps", params=("nums",),
        statement="`nums` has distinct values. One swap exchanges any two values. Return the fewest swaps that sort `nums` increasingly.",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[4, 3, 2, 1]], 2), ex([[1, 5, 4, 3, 2]], 2), ex([[2, 8, 5, 4]], 1)),
        tests=([[1]], [[2, 1]], [[3, 1, 2]], [list(dict.fromkeys(_WAVE))]),
        solve=min_swaps, brute=slow_swaps, gen=lambda r: [r.sample(range(10), r.randint(1, 6))],
    ),
    Spec(
        id="car-fleets", title="How Many Convoys Arrive?", difficulty="advanced", topic="sorting",
        tags=(T, "stack", "greedy"), function="car_fleets", params=("target", "position", "speed"),
        statement=(
            "Cars drive towards `target` on a one-lane road. Car i starts at position[i] (all different) with "
            "speed[i]. A car that catches up with a slower one ahead slows down and drives with it as one convoy. "
            "Return how many convoys arrive at the target (catching up exactly at the target still counts)."
        ),
        constraints=("1 ≤ n ≤ 20,000", "0 ≤ position[i] < target ≤ 10^6", "1 ≤ speed[i] ≤ 10^6"),
        examples=(ex([12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]], 3), ex([10, [3], [3]], 1), ex([100, [0, 2, 4], [4, 2, 1]], 1)),
        tests=([10, [0, 5], [1, 1]], [10, [0, 5], [2, 1]], [10, [6, 8], [3, 2]], [10**6, list(range(0, 10**6, 50)), [(i * 7) % 100 + 1 for i in range(20000)]]),
        solve=car_fleets, brute=slow_fleets, gen=_cars,
    ),
    Spec(
        id="kth-smallest-pair-distance", title="K-th Smallest Pair Distance", difficulty="advanced", topic="sorting",
        tags=(T, "binary search", "two pointers"), function="kth_pair_distance", params=("nums", "k"),
        statement="The distance of a pair is |a - b|. Over all pairs of positions i < j, return the k-th smallest distance. Aim for O(n log n + n log W).",
        constraints=("2 ≤ len(nums) ≤ 10,000", "1 ≤ k ≤ n(n - 1)/2"),
        examples=(ex([[1, 3, 1], 1], 0), ex([[1, 1, 1], 2], 0), ex([[1, 6, 1], 3], 5)),
        tests=([[1, 5], 1], [[3, 1, 2], 3], [[9, 2, 7, 7], 2], [[v % 1000 for v in _WAVE], 1_000_000]),
        solve=kth_pair_distance, brute=lambda nums, k: sorted(abs(a - b) for a, b in itertools.combinations(nums, 2))[k - 1],
        brute_tests=False, gen=lambda r: (lambda v: [v, r.randint(1, len(v) * (len(v) - 1) // 2)])(ints(r, 7, 0, 9, n_min=2)),
    ),
    Spec(
        id="count-fair-pairs", title="Pairs With a Sum in a Range", difficulty="advanced", topic="sorting",
        tags=(T, "binary search", "two pointers"), function="fair_pairs", params=("nums", "lower", "upper"),
        statement="Return how many pairs of positions i < j have lower ≤ nums[i] + nums[j] ≤ upper. Aim for O(n log n).",
        constraints=("1 ≤ len(nums) ≤ 20,000", "lower ≤ upper"),
        examples=(ex([[0, 1, 7, 4, 4, 5], 3, 6], 6), ex([[1, 7, 9, 2, 5], 11, 11], 1)),
        tests=([[1], 0, 5], [[1, 1], 2, 2], [[-1, 0, 1], -1, 0], [_WAVE * 2, -100, 100]),
        solve=fair_pairs,
        brute=lambda nums, lo, hi: sum(lo <= a + b <= hi for a, b in itertools.combinations(nums, 2)),
        gen=lambda r: (lambda a, b: [ints(r, 8, -5, 5, n_min=1), min(a, b), max(a, b)])(r.randint(-8, 8), r.randint(-8, 8)),
    ),
]
