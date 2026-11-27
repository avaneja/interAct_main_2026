"""Arrays (more of them; the first ones are in core.py)."""

import itertools
import math
from collections import Counter

from tools.coding_bank.kit import ints
from tools.coding_bank.spec import Spec, ex

T = "arrays"


def rotate(nums, k):
    k %= len(nums)

    def flip(lo, hi):
        while lo < hi:
            nums[lo], nums[hi] = nums[hi], nums[lo]
            lo, hi = lo + 1, hi - 1

    flip(0, len(nums) - 1)
    flip(0, k - 1)
    flip(k, len(nums) - 1)
    return nums


def majority(nums):
    candidate, count = None, 0
    for n in nums:
        if count == 0:
            candidate = n
        count += 1 if n == candidate else -1
    return candidate


def _with_majority(rng):
    n = rng.randint(1, 9)
    winner = rng.randint(-3, 3)
    nums = [winner] * (n // 2 + 1) + [rng.randint(-3, 3) for _ in range(n - n // 2 - 1)]
    rng.shuffle(nums)
    return [nums]


def next_permutation(nums):
    i = len(nums) - 2
    while i >= 0 and nums[i] >= nums[i + 1]:
        i -= 1
    if i >= 0:
        j = len(nums) - 1
        while nums[j] <= nums[i]:
            j -= 1
        nums[i], nums[j] = nums[j], nums[i]
    nums[i + 1:] = reversed(nums[i + 1:])
    return nums


def slow_next(nums):
    orders = sorted(set(itertools.permutations(nums)))
    at = orders.index(tuple(nums))
    return list(orders[(at + 1) % len(orders)])


def frequent_thirds(nums):
    first = second = None
    c1 = c2 = 0
    for n in nums:
        if n == first:
            c1 += 1
        elif n == second:
            c2 += 1
        elif c1 == 0:
            first, c1 = n, 1
        elif c2 == 0:
            second, c2 = n, 1
        else:
            c1, c2 = c1 - 1, c2 - 1
    return sorted(x for x in {first, second} if x is not None and nums.count(x) > len(nums) // 3)


def first_missing_positive(nums):
    n = len(nums)
    for i in range(n):
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            j = nums[i] - 1
            nums[i], nums[j] = nums[j], nums[i]
    return next((i + 1 for i in range(n) if nums[i] != i + 1), n + 1)


def count_inversions(nums):
    def sort(items):
        if len(items) <= 1:
            return items, 0
        left, a = sort(items[: len(items) // 2])
        right, b = sort(items[len(items) // 2:])
        merged, i, j, count = [], 0, 0, a + b
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                count += len(left) - i
                j += 1
        return merged + left[i:] + right[j:], count

    return sort(nums)[1]


def max_product_run(nums):
    best = high = low = nums[0]
    for n in nums[1:]:
        high, low = max(n, high * n, low * n), min(n, high * n, low * n)
        best = max(best, high)
    return best


def max_gap(nums):
    if len(nums) < 2:
        return 0
    lo, hi = min(nums), max(nums)
    if lo == hi:
        return 0
    size = max(1, (hi - lo) // (len(nums) - 1))
    buckets = {}
    for n in nums:
        b = (n - lo) // size
        low, high = buckets.get(b, (n, n))
        buckets[b] = (min(low, n), max(high, n))
    best, previous = 0, None
    for b in sorted(buckets):
        low, high = buckets[b]
        if previous is not None:
            best = max(best, low - previous)
        previous = high
    return best


def smaller_after(nums):
    ranks = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}
    tree = [0] * (len(ranks) + 1)
    out = []
    for n in reversed(nums):
        r, count = ranks[n] - 1, 0
        while r > 0:
            count += tree[r]
            r -= r & -r
        out.append(count)
        r = ranks[n]
        while r < len(tree):
            tree[r] += 1
            r += r & -r
    return out[::-1]


_WAVE = [(i * 7919) % 10007 - 5000 for i in range(10000)]

SPECS = [
    Spec(
        id="rotate-array", title="Rotate a List In Place", difficulty="intermediate", topic="arrays",
        tags=(T, "two pointers"), function="rotate", params=("nums", "k"),
        statement="Rotate `nums` to the right by `k` steps and return it. Try to use O(1) extra space.",
        constraints=("1 ≤ len(nums) ≤ 20,000", "0 ≤ k ≤ 10^5"),
        examples=(ex([[1, 2, 3, 4, 5, 6, 7], 3], [5, 6, 7, 1, 2, 3, 4]), ex([[-1, -100, 3, 99], 2], [3, 99, -1, -100])),
        tests=([[1], 5], [[1, 2], 0], [[1, 2], 3], [_WAVE, 99999]),
        solve=rotate, brute=lambda nums, k: nums[len(nums) - k % len(nums):] + nums[: len(nums) - k % len(nums)],
        gen=lambda r: [ints(r, 8, n_min=1), r.randint(0, 20)],
    ),
    Spec(
        id="majority-element", title="The Value in More Than Half", difficulty="intermediate", topic="arrays",
        tags=(T, "voting", "hashing"), function="majority", params=("nums",),
        statement="One value fills more than half of `nums`. Return it, using O(1) extra space (the voting trick).",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[3, 2, 3]], 3), ex([[2, 2, 1, 1, 1, 2, 2]], 2)),
        tests=([[1]], [[5, 5]], [[0, 1, 0]], [[7 if i % 2 else (i % 5) for i in range(19999)] + [7, 7]]),
        solve=majority, brute=lambda nums: Counter(nums).most_common(1)[0][0], gen=_with_majority,
    ),
    Spec(
        id="next-permutation", title="Next Permutation", difficulty="intermediate", topic="arrays",
        tags=(T, "two pointers"), function="next_permutation", params=("nums",),
        statement=(
            "Rearrange `nums` into the next ordering in dictionary order and return it. After the last ordering, "
            "wrap round to the first (sorted increasingly). Use O(1) extra space."
        ),
        constraints=("1 ≤ len(nums) ≤ 100",),
        examples=(ex([[1, 2, 3]], [1, 3, 2]), ex([[3, 2, 1]], [1, 2, 3]), ex([[1, 1, 5]], [1, 5, 1])),
        tests=([[1]], [[1, 2]], [[2, 3, 1]], [list(range(100, 0, -1))]),
        solve=next_permutation, brute=slow_next, brute_tests=False, gen=lambda r: [ints(r, 6, 0, 3, n_min=1)],
    ),
    Spec(
        id="frequent-over-third", title="Values in More Than a Third", difficulty="intermediate", topic="arrays",
        tags=(T, "voting", "hashing"), function="frequent_thirds", params=("nums",),
        statement="Return, in increasing order, every value that appears more than len(nums) // 3 times. Aim for O(1) extra space.",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[3, 2, 3]], [3]), ex([[1, 2]], [1, 2]), ex([[1]], [1])),
        tests=([[1, 1, 2, 3]], [[1, 2, 3]], [[2, 2, 1, 1, 1, 2, 2]], [[i % 3 for i in range(20000)] + [1]]),
        solve=frequent_thirds, brute=lambda nums: sorted(v for v, c in Counter(nums).items() if c > len(nums) // 3),
        gen=lambda r: [ints(r, 9, 0, 3, n_min=1)],
    ),
    Spec(
        id="first-missing-positive", title="Smallest Missing Positive", difficulty="advanced", topic="arrays",
        tags=(T, "hashing", "in place"), function="first_missing_positive", params=("nums",),
        statement="Return the smallest positive integer that is not in `nums`, in O(n) time and O(1) extra space.",
        constraints=("1 ≤ len(nums) ≤ 20,000", "-2^31 ≤ nums[i] ≤ 2^31 - 1"),
        examples=(ex([[1, 2, 0]], 3), ex([[3, 4, -1, 1]], 2), ex([[7, 8, 9, 11, 12]], 1)),
        tests=([[1]], [[2]], [[1, 1]], [list(range(20000, 0, -1))]),
        solve=first_missing_positive, brute=lambda nums: next(i for i in itertools.count(1) if i not in nums),
        gen=lambda r: [ints(r, 8, -2, 8, n_min=1)],
    ),
    Spec(
        id="count-inversions", title="Count Out-of-Order Pairs", difficulty="advanced", topic="arrays",
        tags=(T, "merge sort", "divide and conquer"), function="count_inversions", params=("nums",),
        statement="Return how many pairs i < j have nums[i] > nums[j]. Aim for O(n log n).",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[2, 4, 1, 3, 5]], 3, "(2,1), (4,1), (4,3)."), ex([[5, 4, 3, 2, 1]], 10)),
        tests=([[1]], [[1, 1]], [[2, 1]], [_WAVE]),
        solve=count_inversions,
        brute=lambda nums: sum(a > b for a, b in itertools.combinations(nums, 2)),
        gen=lambda r: [ints(r, 10, -5, 5, n_min=1)],
    ),
    Spec(
        id="max-product-run", title="Largest Product of a Run", difficulty="advanced", topic="arrays",
        tags=(T, "dynamic programming"), function="max_product_run", params=("nums",),
        statement="Return the largest product of a non-empty run of consecutive values in `nums`.",
        constraints=("1 ≤ len(nums) ≤ 20,000", "-10 ≤ nums[i] ≤ 10", "every product fits in 64 bits"),
        examples=(ex([[2, 3, -2, 4]], 6), ex([[-2, 0, -1]], 0), ex([[-2, 3, -4]], 24)),
        tests=([[-3]], [[0, 2]], [[-1, -1]], [[(1, -1, 2, 0, -2, 1)[i % 6] for i in range(20000)]]),
        solve=max_product_run,
        brute=lambda nums: max(math.prod(nums[i:j]) for i in range(len(nums)) for j in range(i + 1, len(nums) + 1)),
        gen=lambda r: [ints(r, 8, -4, 4, n_min=1)],
    ),
    Spec(
        id="maximum-gap", title="Largest Gap After Sorting", difficulty="advanced", topic="arrays",
        tags=(T, "bucket sort", "sorting"), function="max_gap", params=("nums",),
        statement=(
            "Return the largest difference between two neighbours once `nums` is sorted (0 with fewer than two "
            "values). Aim for O(n) time: comparison sorting is O(n log n)."
        ),
        constraints=("1 ≤ len(nums) ≤ 20,000", "0 ≤ nums[i] ≤ 10^9"),
        examples=(ex([[3, 6, 9, 1]], 3), ex([[10]], 0)),
        tests=([[1, 1]], [[1, 10]], [[5, 1, 3]], [[(i * 7919) % 10**9 for i in range(20000)]]),
        solve=max_gap, brute=lambda nums: max((b - a for a, b in zip(sorted(nums), sorted(nums)[1:])), default=0),
        gen=lambda r: [ints(r, 9, 0, 40, n_min=1)],
    ),
    Spec(
        id="smaller-after-self", title="Count Smaller Values to the Right", difficulty="advanced", topic="arrays",
        tags=(T, "binary indexed tree", "merge sort"), function="smaller_after", params=("nums",),
        statement="For each index i, return how many values to the right of i are smaller than nums[i]. Aim for O(n log n).",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[5, 2, 6, 1]], [2, 1, 1, 0]), ex([[-1, -1]], [0, 0])),
        tests=([[1]], [[2, 1]], [[1, 2, 1]], [_WAVE]),
        solve=smaller_after, brute=lambda nums: [sum(x < n for x in nums[i + 1:]) for i, n in enumerate(nums)],
        gen=lambda r: [ints(r, 9, -4, 4, n_min=1)],
    ),
]
