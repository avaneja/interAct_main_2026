"""Binary search (more of them; the first one is in core.py). Slow solutions scan every candidate."""

import heapq
import itertools
from bisect import bisect_left
from math import isqrt

from tools.coding_bank.kit import ints, sorted_ints
from tools.coding_bank.spec import Spec, ex

T = "binary search"


def search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        lo, hi = (mid + 1, hi) if nums[mid] < target else (lo, mid - 1)
    return -1


def insert_position(nums, target):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (mid + 1, hi) if nums[mid] < target else (lo, mid)
    return lo


def floor_sqrt(x):
    lo, hi = 0, x
    while lo < hi:
        mid = (lo + hi + 1) // 2
        lo, hi = (mid, hi) if mid * mid <= x else (lo, mid - 1)
    return lo


def mountain_peak(arr):
    lo, hi = 0, len(arr) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (mid + 1, hi) if arr[mid] < arr[mid + 1] else (lo, mid)
    return lo


def _mountain(rng):
    up, down = rng.randint(1, 4), rng.randint(1, 4)
    peak = rng.randint(up + down, 60)
    left = sorted(rng.sample(range(peak), up))
    right = sorted(rng.sample(range(peak), down), reverse=True)
    return [left + [peak] + right]


def is_square(num):
    lo, hi = 1, num
    while lo <= hi:
        mid = (lo + hi) // 2
        if mid * mid == num:
            return True
        lo, hi = (mid + 1, hi) if mid * mid < num else (lo, mid - 1)
    return False


def first_and_last(nums, target):
    left = insert_position(nums, target)
    if left == len(nums) or nums[left] != target:
        return [-1, -1]
    return [left, insert_position(nums, target + 1) - 1]


def rotated_minimum(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (mid + 1, hi) if nums[mid] > nums[hi] else (lo, mid)
    return nums[lo]


def _rotated(rng):
    values = sorted(rng.sample(range(-30, 30), rng.randint(1, 8)))
    k = rng.randrange(len(values))
    return [values[k:] + values[:k]]


def eating_speed(piles, h):
    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo + hi) // 2
        hours = sum((p + mid - 1) // mid for p in piles)
        lo, hi = (lo, mid) if hours <= h else (mid + 1, hi)
    return lo


def slow_speed(piles, h):
    return next(k for k in itertools.count(1) if sum((p + k - 1) // k for p in piles) <= h)


def ship_capacity(weights, days):
    def fits(capacity):
        needed, load = 1, 0
        for w in weights:
            if load + w > capacity:
                needed, load = needed + 1, 0
            load += w
        return needed <= days

    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if fits(mid) else (mid + 1, hi)
    return lo


def slow_ship(weights, days):
    best = sum(weights)
    for cuts in itertools.combinations(range(1, len(weights)), min(days, len(weights)) - 1):
        edges = [0, *cuts, len(weights)]
        best = min(best, max(sum(weights[a:b]) for a, b in zip(edges, edges[1:])))
    return best


def search_matrix(matrix, target):
    rows, cols = len(matrix), len(matrix[0])
    lo, hi = 0, rows * cols - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        value = matrix[mid // cols][mid % cols]
        if value == target:
            return True
        lo, hi = (mid + 1, hi) if value < target else (lo, mid - 1)
    return False


def _sorted_matrix(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    values = sorted(rng.sample(range(-40, 40), rows * cols))
    return [[values[r * cols:(r + 1) * cols] for r in range(rows)], rng.randint(-40, 40)]


def median_two(a, b):
    if len(a) > len(b):
        a, b = b, a
    total, lo, hi = len(a) + len(b), 0, len(a)
    while True:
        i = (lo + hi) // 2
        j = (total + 1) // 2 - i
        a_left = a[i - 1] if i else float("-inf")
        a_right = a[i] if i < len(a) else float("inf")
        b_left = b[j - 1] if j else float("-inf")
        b_right = b[j] if j < len(b) else float("inf")
        if a_left <= b_right and b_left <= a_right:
            if total % 2:
                return float(max(a_left, b_left))
            return (max(a_left, b_left) + min(a_right, b_right)) / 2
        lo, hi = (lo, i - 1) if a_left > b_right else (i + 1, hi)


def slow_median(a, b):
    merged = sorted(a + b)
    n = len(merged)
    return float(merged[n // 2]) if n % 2 else (merged[n // 2 - 1] + merged[n // 2]) / 2


def split_largest(nums, k):
    lo, hi = max(nums), sum(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        parts, load = 1, 0
        for n in nums:
            if load + n > mid:
                parts, load = parts + 1, 0
            load += n
        lo, hi = (lo, mid) if parts <= k else (mid + 1, hi)
    return lo


def kth_in_matrix(matrix, k):
    n = len(matrix)
    lo, hi = matrix[0][0], matrix[-1][-1]
    while lo < hi:
        mid = (lo + hi) // 2
        count, col = 0, n - 1
        for row in matrix:
            while col >= 0 and row[col] > mid:
                col -= 1
            count += col + 1
        lo, hi = (lo, mid) if count >= k else (mid + 1, hi)
    return lo


def _sorted_square(rng):
    n = rng.randint(1, 4)
    matrix = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            matrix[r][c] = max(matrix[r - 1][c] if r else -5, matrix[r][c - 1] if c else -5) + rng.randint(0, 3)
    return [matrix, rng.randint(1, n * n)]


def max_min_distance(position, m):
    position = sorted(position)

    def fits(gap):
        count, last = 1, position[0]
        for p in position[1:]:
            if p - last >= gap:
                count, last = count + 1, p
        return count >= m

    lo, hi = 1, position[-1] - position[0]
    while lo < hi:
        mid = (lo + hi + 1) // 2
        lo, hi = (mid, hi) if fits(mid) else (lo, mid - 1)
    return lo


def slow_distance(position, m):
    return max(min(b - a for a, b in zip(c, c[1:])) for c in itertools.combinations(sorted(position), m))


def bouquet_day(bloom_day, m, k):
    if m * k > len(bloom_day):
        return -1

    def bouquets(day):
        made = run = 0
        for d in bloom_day:
            run = run + 1 if d <= day else 0
            if run == k:
                made, run = made + 1, 0
        return made

    lo, hi = min(bloom_day), max(bloom_day)
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if bouquets(mid) >= m else (mid + 1, hi)
    return lo


def slow_bouquets(bloom_day, m, k):
    for day in sorted(set(bloom_day)):
        made = run = 0
        for d in bloom_day:
            run = run + 1 if d <= day else 0
            if run == k:
                made, run = made + 1, 0
        if made >= m:
            return day
    return -1


_BIG = list(range(-50000, 50000, 3))

SPECS = [
    Spec(
        id="binary-search", title="Binary Search", difficulty="beginner", topic="binary-search",
        tags=(T, "arrays"), function="search", params=("nums", "target"),
        statement="`nums` is sorted increasingly with distinct values. Return the index of `target`, or -1, in O(log n).",
        constraints=("1 ≤ len(nums) ≤ 50,000",),
        examples=(ex([[-1, 0, 3, 5, 9, 12], 9], 4), ex([[-1, 0, 3, 5, 9, 12], 2], -1)),
        tests=([[5], 5], [[5], -5], [[1, 3], 3], [_BIG, 49997]),
        solve=search, brute=lambda nums, t: nums.index(t) if t in nums else -1,
        gen=lambda r: [sorted(r.sample(range(-20, 20), r.randint(1, 8))), r.randint(-20, 20)],
    ),
    Spec(
        id="search-insert-position", title="Where Would It Go?", difficulty="beginner", topic="binary-search",
        tags=(T, "arrays"), function="insert_position", params=("nums", "target"),
        statement="`nums` is sorted with distinct values. Return the index of `target`, or where it would be inserted to keep the order. O(log n).",
        constraints=("1 ≤ len(nums) ≤ 50,000",),
        examples=(ex([[1, 3, 5, 6], 5], 2), ex([[1, 3, 5, 6], 2], 1), ex([[1, 3, 5, 6], 7], 4)),
        tests=([[1], 0], [[1], 2], [[1, 3], 2], [_BIG, 0]),
        solve=insert_position, brute=lambda nums, t: sum(n < t for n in nums),
        gen=lambda r: [sorted(r.sample(range(-20, 20), r.randint(1, 8))), r.randint(-21, 21)],
    ),
    Spec(
        id="integer-square-root", title="Whole Square Root", difficulty="beginner", topic="binary-search",
        tags=(T, "math"), function="floor_sqrt", params=("x",),
        statement="Return the square root of `x` rounded down, without a built-in square-root function.",
        constraints=("0 ≤ x ≤ 2^31 - 1",),
        examples=(ex([4], 2), ex([8], 2, "√8 ≈ 2.83.")),
        tests=([0], [1], [99], [2**31 - 1]),
        solve=floor_sqrt, brute=isqrt, gen=lambda r: [r.randint(0, 10_000)],
    ),
    Spec(
        id="mountain-peak", title="Top of the Mountain", difficulty="beginner", topic="binary-search",
        tags=(T, "arrays"), function="mountain_peak", params=("arr",),
        statement=(
            "`arr` strictly increases to a single peak and then strictly decreases (both sides non-empty). Return "
            "the peak's index in O(log n)."
        ),
        constraints=("3 ≤ len(arr) ≤ 50,000",),
        examples=(ex([[0, 1, 0]], 1), ex([[0, 10, 5, 2]], 1), ex([[3, 5, 3, 2, 0]], 1)),
        tests=([[1, 3, 2]], [[0, 1, 2, 3, 1]], [[5, 6, 4, 3, 2, 1]], [list(range(30000)) + list(range(29998, -1, -1))]),
        solve=mountain_peak, brute=lambda arr: arr.index(max(arr)), gen=_mountain,
    ),
    Spec(
        id="perfect-square", title="Is It a Perfect Square?", difficulty="beginner", topic="binary-search",
        tags=(T, "math"), function="is_square", params=("num",),
        statement="Return true if the positive integer `num` is the square of an integer, without a square-root function.",
        constraints=("1 ≤ num ≤ 2^31 - 1",),
        examples=(ex([16], True), ex([14], False)),
        tests=([1], [2], [808201], [2**31 - 1]),
        solve=is_square, brute=lambda n: isqrt(n) ** 2 == n, gen=lambda r: [r.choice([r.randint(1, 500) ** 2, r.randint(1, 10_000)])],
    ),
    Spec(
        id="first-and-last-position", title="First and Last Position of a Value", difficulty="intermediate",
        topic="binary-search", tags=(T, "arrays"), function="first_and_last", params=("nums", "target"),
        statement="`nums` is sorted increasingly (values may repeat). Return [first index, last index] of `target`, or [-1, -1]. O(log n).",
        constraints=("0 ≤ len(nums) ≤ 50,000",),
        examples=(ex([[5, 7, 7, 8, 8, 10], 8], [3, 4]), ex([[5, 7, 7, 8, 8, 10], 6], [-1, -1]), ex([[], 0], [-1, -1])),
        tests=([[1], 1], [[2, 2], 2], [[1, 2, 3], 2], [sorted(i // 5 for i in range(50000)), 7777]),
        solve=first_and_last,
        brute=lambda nums, t: [nums.index(t), len(nums) - 1 - nums[::-1].index(t)] if t in nums else [-1, -1],
        gen=lambda r: [sorted_ints(r, 9, 0, 5), r.randint(0, 6)],
    ),
    Spec(
        id="rotated-minimum", title="Smallest Value in a Rotated List", difficulty="intermediate", topic="binary-search",
        tags=(T, "arrays"), function="rotated_minimum", params=("nums",),
        statement="A sorted list of distinct values was rotated (like [4, 5, 1, 2, 3]). Return its smallest value in O(log n).",
        constraints=("1 ≤ len(nums) ≤ 50,000",),
        examples=(ex([[3, 4, 5, 1, 2]], 1), ex([[4, 5, 6, 7, 0, 1, 2]], 0), ex([[11, 13, 15, 17]], 11)),
        tests=([[1]], [[2, 1]], [[1, 2]], [_BIG[20000:] + _BIG[:20000]]),
        solve=rotated_minimum, brute=min, gen=_rotated,
    ),
    Spec(
        id="delivery-rider-speed", title="Slowest Speed to Finish in Time", difficulty="intermediate",
        topic="binary-search", tags=(T, "binary search on answer"), function="eating_speed", params=("piles", "h"),
        statement=(
            "A rider must deliver every order in `piles` (piles[i] parcels at stop i) within `h` hours. At speed k "
            "they deliver up to k parcels an hour and work on one stop per hour (a stop with fewer than k parcels "
            "still takes the whole hour). Return the smallest k that finishes in time."
        ),
        constraints=("1 ≤ len(piles) ≤ 10,000", "len(piles) ≤ h ≤ 10^9", "1 ≤ piles[i] ≤ 10^9"),
        examples=(ex([[3, 6, 7, 11], 8], 4), ex([[30, 11, 23, 4, 20], 5], 30), ex([[30, 11, 23, 4, 20], 6], 23)),
        tests=([[1], 1], [[10], 3], [[5, 5], 4], [[(i * 7919) % 10**9 + 1 for i in range(10000)], 10**6]),
        solve=eating_speed, brute=slow_speed, brute_tests=False,
        gen=lambda r: (lambda p: [p, r.randint(len(p), len(p) * 4)])(ints(r, 6, 1, 20, n_min=1)),
    ),
    Spec(
        id="ship-within-days", title="Smallest Truck to Ship in D Days", difficulty="intermediate",
        topic="binary-search", tags=(T, "binary search on answer", "greedy"), function="ship_capacity", params=("weights", "days"),
        statement=(
            "Packages must ship in the given order, some each day, within `days` days. A truck carries at most its "
            "capacity each day. Return the smallest capacity that ships everything in time."
        ),
        constraints=("1 ≤ days ≤ len(weights) ≤ 20,000", "1 ≤ weights[i] ≤ 500"),
        examples=(ex([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5], 15), ex([[3, 2, 2, 4, 1, 4], 3], 6), ex([[1, 2, 3, 1, 1], 4], 3)),
        tests=([[5], 1], [[1, 1], 2], [[7, 2, 5, 10, 8], 2], [[(i * 37) % 500 + 1 for i in range(20000)], 17]),
        solve=ship_capacity, brute=slow_ship, brute_tests=False,
        gen=lambda r: (lambda w: [w, r.randint(1, len(w))])(ints(r, 7, 1, 9, n_min=1)),
    ),
    Spec(
        id="search-sorted-matrix", title="Find a Value in a Sorted Grid", difficulty="intermediate",
        topic="binary-search", tags=(T, "matrix"), function="search_matrix", params=("matrix", "target"),
        statement=(
            "Each row of `matrix` is sorted, and each row starts after the previous one ends. Return true if `target` "
            "is in it, in O(log(rows × columns))."
        ),
        constraints=("1 ≤ rows, columns ≤ 100",),
        examples=(ex([[[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 3], True), ex([[[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 13], False)),
        tests=([[[1]], 1], [[[1]], 2], [[[1], [3]], 3], [[[r * 100 + c for c in range(100)] for r in range(100)], 4242]),
        solve=search_matrix, brute=lambda m, t: any(t in row for row in m), gen=_sorted_matrix,
    ),
    Spec(
        id="median-of-two-sorted", title="Median of Two Sorted Lists", difficulty="advanced", topic="binary-search",
        tags=(T, "divide and conquer"), function="median_two", params=("a", "b"),
        statement="`a` and `b` are sorted. Return the median of all their values together, in O(log(min(m, n))).",
        constraints=("0 ≤ len(a), len(b) ≤ 10,000", "1 ≤ len(a) + len(b)"),
        examples=(ex([[1, 3], [2]], 2.0), ex([[1, 2], [3, 4]], 2.5)),
        tests=([[], [1]], [[2], []], [[1, 1], [1, 1]], [list(range(0, 20000, 2)), list(range(1, 20001, 2))]),
        solve=median_two, brute=slow_median,
        gen=lambda r: (lambda a, b: [a, b] if a or b else [[1], []])(sorted_ints(r, 5), sorted_ints(r, 5)),
    ),
    Spec(
        id="split-array-largest-sum", title="Split Into K Parts With the Smallest Largest Sum", difficulty="advanced",
        topic="binary-search", tags=(T, "binary search on answer", "dynamic programming"), function="split_largest", params=("nums", "k"),
        statement="Split `nums` into `k` non-empty runs of consecutive values. Return the smallest possible value of the largest run sum.",
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000", "0 ≤ nums[i] ≤ 10^6"),
        examples=(ex([[7, 2, 5, 10, 8], 2], 18), ex([[1, 2, 3, 4, 5], 2], 9), ex([[1, 4, 4], 3], 4)),
        tests=([[5], 1], [[0, 0], 2], [[1, 1, 1], 2], [[(i * 7919) % 10**6 for i in range(20000)], 37]),
        solve=split_largest, brute=lambda nums, k: slow_ship(nums, k), brute_tests=False,
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 7, 0, 9, n_min=1)),
    ),
    Spec(
        id="kth-in-sorted-matrix", title="K-th Smallest in a Sorted Grid", difficulty="advanced", topic="binary-search",
        tags=(T, "matrix", "heap"), function="kth_in_matrix", params=("matrix", "k"),
        statement="Every row and every column of the n × n `matrix` is sorted increasingly. Return its k-th smallest value, using less than O(n²) memory.",
        constraints=("1 ≤ n ≤ 300", "1 ≤ k ≤ n²"),
        examples=(ex([[[1, 5, 9], [10, 11, 13], [12, 13, 15]], 8], 13), ex([[[-5]], 1], -5)),
        tests=([[[1, 2], [1, 3]], 2], [[[1, 2], [3, 4]], 4], [[[1, 1], [1, 1]], 3], [[[r + c for c in range(150)] for r in range(150)], 11250]),
        solve=kth_in_matrix, brute=lambda m, k: sorted(v for row in m for v in row)[k - 1], gen=_sorted_square,
    ),
    Spec(
        id="max-min-distance", title="Spread Out the Charging Stations", difficulty="advanced", topic="binary-search",
        tags=(T, "binary search on answer", "greedy"), function="max_min_distance", params=("position", "m"),
        statement=(
            "Place `m` charging stations at some of the distinct `position`s along a road. Return the largest "
            "possible distance between the two closest stations."
        ),
        constraints=("2 ≤ m ≤ len(position) ≤ 20,000", "1 ≤ position[i] ≤ 10^9"),
        examples=(ex([[1, 2, 3, 4, 7], 3], 3), ex([[5, 4, 3, 2, 1, 1000000000], 2], 999999999)),
        tests=([[1, 2], 2], [[1, 5, 9], 3], [[1, 2, 8, 4, 9], 3], [[(i * 7919) % 10**9 + 1 for i in range(20000)], 1000]),
        solve=max_min_distance, brute=slow_distance, brute_tests=False,
        gen=lambda r: (lambda p: [p, r.randint(2, len(p))])(r.sample(range(1, 30), r.randint(2, 7))),
    ),
    Spec(
        id="bouquet-day", title="Earliest Day for M Bouquets", difficulty="advanced", topic="binary-search",
        tags=(T, "binary search on answer"), function="bouquet_day", params=("bloom_day", "m", "k"),
        statement=(
            "Flower i blooms on day bloom_day[i]. A bouquet needs `k` neighbouring bloomed flowers, and each flower "
            "goes in at most one bouquet. Return the earliest day you can make `m` bouquets, or -1."
        ),
        constraints=("1 ≤ len(bloom_day) ≤ 20,000", "1 ≤ m, k ≤ 10^6"),
        examples=(ex([[1, 10, 3, 10, 2], 3, 1], 3), ex([[1, 10, 3, 10, 2], 3, 2], -1), ex([[7, 7, 7, 7, 12, 7, 7], 2, 3], 12)),
        tests=([[5], 1, 1], [[5], 1, 2], [[2, 1, 2], 1, 3], [[(i * 7919) % 10**9 + 1 for i in range(20000)], 30, 50]),
        solve=bouquet_day, brute=slow_bouquets, brute_tests=False,
        gen=lambda r: [ints(r, 8, 1, 9, n_min=1), r.randint(1, 3), r.randint(1, 3)],
    ),
]
