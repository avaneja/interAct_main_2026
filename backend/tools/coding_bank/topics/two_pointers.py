"""Two pointers (more of them; the first ones are in core.py)."""

import itertools

from tools.coding_bank.kit import ints, sorted_ints, word
from tools.coding_bank.spec import Spec, ex

T = "two pointers"


def dedupe_sorted_array(nums):
    write = 0
    for n in nums:
        if write == 0 or nums[write - 1] != n:
            nums[write] = n
            write += 1
    return nums[:write]


def sorted_squares(nums):
    out, lo, hi = [0] * len(nums), 0, len(nums) - 1
    for k in range(len(nums) - 1, -1, -1):
        if abs(nums[lo]) > abs(nums[hi]):
            out[k], lo = nums[lo] ** 2, lo + 1
        else:
            out[k], hi = nums[hi] ** 2, hi - 1
    return out


def is_subsequence(s, t):
    i = 0
    for c in t:
        if i < len(s) and s[i] == c:
            i += 1
    return i == len(s)


def slow_subsequence(s, t):
    return any("".join(t[i] for i in idx) == s for idx in itertools.combinations(range(len(t)), len(s)))


def almost_palindrome(s):
    def is_pal(lo, hi):
        while lo < hi:
            if s[lo] != s[hi]:
                return False
            lo, hi = lo + 1, hi - 1
        return True

    lo, hi = 0, len(s) - 1
    while lo < hi:
        if s[lo] != s[hi]:
            return is_pal(lo + 1, hi) or is_pal(lo, hi - 1)
        lo, hi = lo + 1, hi - 1
    return True


def two_sum_sorted(numbers, target):
    lo, hi = 0, len(numbers) - 1
    while lo < hi:
        total = numbers[lo] + numbers[hi]
        if total == target:
            return [lo + 1, hi + 1]
        if total < target:
            lo += 1
        else:
            hi -= 1
    return []


def _sorted_pair(rng):
    """Distinct sorted values where exactly one pair makes the target."""
    nums = rng.sample(range(-20, 21), rng.randint(2, 8))
    a, b = nums[0], nums[1]
    keep = [a, b]
    for n in nums[2:]:
        if all(n + m != a + b for m in keep):
            keep.append(n)
    return [sorted(keep), a + b]


def three_sum(nums):
    nums, out = sorted(nums), []
    for i in range(len(nums) - 2):
        if i and nums[i] == nums[i - 1]:
            continue
        lo, hi = i + 1, len(nums) - 1
        while lo < hi:
            total = nums[i] + nums[lo] + nums[hi]
            if total < 0:
                lo += 1
            elif total > 0:
                hi -= 1
            else:
                out.append([nums[i], nums[lo], nums[hi]])
                lo += 1
                while lo < hi and nums[lo] == nums[lo - 1]:
                    lo += 1
    return out


def most_water(height):
    lo, hi, best = 0, len(height) - 1, 0
    while lo < hi:
        best = max(best, (hi - lo) * min(height[lo], height[hi]))
        if height[lo] < height[hi]:
            lo += 1
        else:
            hi -= 1
    return best


def sort_colors(nums):
    lo, mid, hi = 0, 0, len(nums) - 1
    while mid <= hi:
        if nums[mid] == 0:
            nums[lo], nums[mid] = nums[mid], nums[lo]
            lo, mid = lo + 1, mid + 1
        elif nums[mid] == 2:
            nums[mid], nums[hi] = nums[hi], nums[mid]
            hi -= 1
        else:
            mid += 1
    return nums


def three_sum_closest(nums, target):
    nums, best = sorted(nums), None
    for i in range(len(nums) - 2):
        lo, hi = i + 1, len(nums) - 1
        while lo < hi:
            total = nums[i] + nums[lo] + nums[hi]
            if best is None or (abs(total - target), total) < (abs(best - target), best):
                best = total
            if total < target:
                lo += 1
            elif total > target:
                hi -= 1
            else:
                return total
    return best


def four_sum(nums, target):
    nums, out = sorted(nums), []
    n = len(nums)
    for i in range(n - 3):
        if i and nums[i] == nums[i - 1]:
            continue
        for j in range(i + 1, n - 2):
            if j > i + 1 and nums[j] == nums[j - 1]:
                continue
            lo, hi = j + 1, n - 1
            while lo < hi:
                total = nums[i] + nums[j] + nums[lo] + nums[hi]
                if total < target:
                    lo += 1
                elif total > target:
                    hi -= 1
                else:
                    out.append([nums[i], nums[j], nums[lo], nums[hi]])
                    lo += 1
                    while lo < hi and nums[lo] == nums[lo - 1]:
                        lo += 1
    return out


def count_subsequences(nums, target):
    mod = 10**9 + 7
    nums = sorted(nums)
    lo, hi, count = 0, len(nums) - 1, 0
    while lo <= hi:
        if nums[lo] + nums[hi] <= target:
            count = (count + pow(2, hi - lo, mod)) % mod
            lo += 1
        else:
            hi -= 1
    return count


def slow_subsequences(nums, target):
    return sum(
        min(chosen) + max(chosen) <= target
        for size in range(1, len(nums) + 1)
        for chosen in itertools.combinations(nums, size)
    ) % (10**9 + 7)


def triangle_count(nums):
    nums, count = sorted(nums), 0
    for k in range(len(nums) - 1, 1, -1):
        lo, hi = 0, k - 1
        while lo < hi:
            if nums[lo] + nums[hi] > nums[k]:
                count += hi - lo
                hi -= 1
            else:
                lo += 1
    return count


def shortest_unsorted(nums):
    n, high, low = len(nums), float("-inf"), float("inf")
    end, start = -1, 0
    for i in range(n):
        high = max(high, nums[i])
        if nums[i] < high:
            end = i
        low = min(low, nums[n - 1 - i])
        if nums[n - 1 - i] > low:
            start = n - 1 - i
    return end - start + 1 if end != -1 else 0


def slow_unsorted(nums):
    ordered = sorted(nums)
    wrong = [i for i in range(len(nums)) if nums[i] != ordered[i]]
    return wrong[-1] - wrong[0] + 1 if wrong else 0


_WAVE = [(i * 7919) % 10007 - 5000 for i in range(10000)]

SPECS = [
    Spec(
        id="dedupe-sorted-array", title="Remove Duplicates From a Sorted List", difficulty="beginner",
        topic="two-pointers", tags=(T, "arrays"), function="dedupe_sorted_array", params=("nums",),
        statement="`nums` is sorted. Remove repeats in place so each value appears once, and return the values that are left, in order.",
        constraints=("1 ≤ len(nums) ≤ 30,000",),
        examples=(ex([[1, 1, 2]], [1, 2]), ex([[0, 0, 1, 1, 1, 2, 2, 3, 3, 4]], [0, 1, 2, 3, 4])),
        tests=([[1]], [[2, 2, 2]], [[-1, 0, 0, 5]], [sorted(i // 3 for i in range(30000))]),
        solve=dedupe_sorted_array, brute=lambda nums: sorted(set(nums)), gen=lambda r: [sorted_ints(r, 9, 0, 5, n_min=1)],
    ),
    Spec(
        id="sorted-squares", title="Squares of a Sorted List", difficulty="beginner", topic="two-pointers",
        tags=(T, "sorting"), function="sorted_squares", params=("nums",),
        statement="`nums` is sorted increasingly (it may hold negatives). Return the squares of its values, sorted, in O(n).",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[-4, -1, 0, 3, 10]], [0, 1, 9, 16, 100]), ex([[-7, -3, 2, 3, 11]], [4, 9, 9, 49, 121])),
        tests=([[0]], [[-2]], [[-3, -2, -1]], [sorted(_WAVE)]),
        solve=sorted_squares, brute=lambda nums: sorted(n * n for n in nums), gen=lambda r: [sorted_ints(r, 9, n_min=1)],
    ),
    Spec(
        id="is-subsequence", title="Is It a Subsequence?", difficulty="beginner", topic="two-pointers",
        tags=(T, "strings"), function="is_subsequence", params=("s", "t"),
        statement="Return true if `s` can be made by deleting some characters of `t` (possibly none) without reordering the rest.",
        constraints=("0 ≤ len(s) ≤ 100", "0 ≤ len(t) ≤ 10,000"),
        examples=(ex(["abc", "ahbgdc"], True), ex(["axc", "ahbgdc"], False)),
        tests=(["", "abc"], ["a", ""], ["aa", "aba"], ["abcdefghij" * 10, "".join("abcdefghij"[(i * 3) % 10] for i in range(10000))]),
        solve=is_subsequence, brute=slow_subsequence, brute_tests=False,
        gen=lambda r: [word(r, 3, "ab"), word(r, 7, "ab")],
    ),
    Spec(
        id="palindrome-after-one-deletion", title="Palindrome After Deleting One Letter", difficulty="beginner",
        topic="two-pointers", tags=(T, "strings"), function="almost_palindrome", params=("s",),
        statement="Return true if `s` is a palindrome, or can become one by deleting exactly one character.",
        constraints=("1 ≤ len(s) ≤ 100,000",),
        examples=(ex(["aba"], True), ex(["abca"], True, "Delete 'c'."), ex(["abc"], False)),
        tests=(["a"], ["ab"], ["deeee"], ["ab" * 25000 + "c" + "ba" * 25000]),
        solve=almost_palindrome,
        brute=lambda s: s == s[::-1] or any((t := s[:i] + s[i + 1:]) == t[::-1] for i in range(len(s))),
        gen=lambda r: [word(r, 8, "ab", n_min=1)],
    ),
    Spec(
        id="two-sum-sorted", title="Pair With a Target Sum in a Sorted List", difficulty="intermediate",
        topic="two-pointers", tags=(T, "binary search"), function="two_sum_sorted", params=("numbers", "target"),
        statement=(
            "`numbers` is sorted increasingly and exactly one pair adds up to `target`. Return the pair's positions "
            "counted from 1, [i, j] with i < j, using O(1) extra space."
        ),
        constraints=("2 ≤ len(numbers) ≤ 30,000",),
        examples=(ex([[2, 7, 11, 15], 9], [1, 2]), ex([[2, 3, 4], 6], [1, 3]), ex([[-1, 0], -1], [1, 2])),
        tests=([[1, 2], 3], [[0, 0, 3, 4], 0], [[-3, 1, 5, 9], 6], [[2 * i for i in range(29999)] + [10**6 + 1], 10**6 + 1]),
        solve=two_sum_sorted,
        brute=lambda nums, t: next([i + 1, j + 1] for i, j in itertools.combinations(range(len(nums)), 2) if nums[i] + nums[j] == t),
        gen=_sorted_pair,
    ),
    Spec(
        id="three-sum", title="Triples That Sum to Zero", difficulty="intermediate", topic="two-pointers",
        tags=(T, "sorting"), function="three_sum", params=("nums",), compare="any_order_nested",
        statement="Return every distinct triple of values from three different positions of `nums` that adds up to 0, in any order.",
        constraints=("3 ≤ len(nums) ≤ 3,000",),
        examples=(ex([[-1, 0, 1, 2, -1, -4]], [[-1, -1, 2], [-1, 0, 1]]), ex([[0, 1, 1]], []), ex([[0, 0, 0]], [[0, 0, 0]])),
        tests=([[1, 2, -3]], [[0, 0, 0, 0]], [[-2, 0, 1, 1, 2]], [[(i * 7) % 61 - 30 for i in range(3000)]]),
        solve=three_sum,
        brute=lambda nums: [list(t) for t in {tuple(sorted(c)) for c in itertools.combinations(nums, 3) if sum(c) == 0}],
        gen=lambda r: [ints(r, 8, -4, 4, n_min=3)],
    ),
    Spec(
        id="container-most-water", title="Container With the Most Water", difficulty="intermediate", topic="two-pointers",
        tags=(T, "greedy"), function="most_water", params=("height",),
        statement=(
            "Line i stands at x = i with height height[i]. Two lines and the x-axis form a container. Return the "
            "most water a container can hold (width × the shorter line). Aim for O(n)."
        ),
        constraints=("2 ≤ len(height) ≤ 20,000",),
        examples=(ex([[1, 8, 6, 2, 5, 4, 8, 3, 7]], 49), ex([[1, 1]], 1)),
        tests=([[0, 5]], [[4, 3, 2, 1, 4]], [[1, 2, 1]], [[abs(v) for v in _WAVE]]),
        solve=most_water, brute=lambda h: max((j - i) * min(h[i], h[j]) for i, j in itertools.combinations(range(len(h)), 2)),
        gen=lambda r: [ints(r, 9, 0, 9, n_min=2)],
    ),
    Spec(
        id="sort-colours", title="Sort Three Colours in One Pass", difficulty="intermediate", topic="two-pointers",
        tags=(T, "sorting", "dutch national flag"), function="sort_colors", params=("nums",),
        statement="`nums` holds only 0, 1 and 2. Sort it in place in one pass with O(1) extra space (no library sort), and return it.",
        constraints=("1 ≤ len(nums) ≤ 30,000",),
        examples=(ex([[2, 0, 2, 1, 1, 0]], [0, 0, 1, 1, 2, 2]), ex([[2, 0, 1]], [0, 1, 2])),
        tests=([[0]], [[2, 2]], [[1, 0]], [[(i * i) % 3 for i in range(30000)]]),
        solve=sort_colors, brute=sorted, gen=lambda r: [ints(r, 10, 0, 2, n_min=1)],
    ),
    Spec(
        id="three-sum-closest", title="Triple Sum Closest to a Target", difficulty="intermediate", topic="two-pointers",
        tags=(T, "sorting"), function="three_sum_closest", params=("nums", "target"),
        statement=(
            "Return the sum of three values from different positions of `nums` that is closest to `target`. If two "
            "sums are equally close, return the smaller one."
        ),
        constraints=("3 ≤ len(nums) ≤ 1,000", "-10^4 ≤ target ≤ 10^4"),
        examples=(ex([[-1, 2, 1, -4], 1], 2), ex([[0, 0, 0], 1], 0)),
        tests=([[1, 1, 1], 0], [[1, 2, 4, 8], 10], [[-5, -5, 1, 2, 3], 0], [[(i * 37) % 2001 - 1000 for i in range(1000)], 777]),
        solve=three_sum_closest,
        brute=lambda nums, t: min((sum(c) for c in itertools.combinations(nums, 3)), key=lambda s: (abs(s - t), s)),
        gen=lambda r: [ints(r, 7, -9, 9, n_min=3), r.randint(-15, 15)],
    ),
    Spec(
        id="four-sum", title="Quadruples With a Target Sum", difficulty="advanced", topic="two-pointers",
        tags=(T, "sorting"), function="four_sum", params=("nums", "target"), compare="any_order_nested",
        statement="Return every distinct set of four values from four different positions of `nums` that adds up to `target`, in any order.",
        constraints=("1 ≤ len(nums) ≤ 200", "-10^9 ≤ nums[i], target ≤ 10^9"),
        examples=(ex([[1, 0, -1, 0, -2, 2], 0], [[-2, -1, 1, 2], [-2, 0, 0, 2], [-1, 0, 0, 1]]), ex([[2, 2, 2, 2, 2], 8], [[2, 2, 2, 2]])),
        tests=([[1, 2, 3], 6], [[0, 0, 0, 0], 0], [[1, -2, -5, -4, -3, 3, 3, 5], -11], [[(i * 13) % 41 - 20 for i in range(200)], 7]),
        solve=four_sum,
        brute=lambda nums, t: [list(q) for q in {tuple(sorted(c)) for c in itertools.combinations(nums, 4) if sum(c) == t}],
        brute_tests=False, gen=lambda r: [ints(r, 8, -4, 4, n_min=1), r.randint(-4, 4)],
    ),
    Spec(
        id="subsequences-within-target", title="Subsequences With Small Min Plus Max", difficulty="advanced",
        topic="two-pointers", tags=(T, "sorting", "math"), function="count_subsequences", params=("nums", "target"),
        statement=(
            "Return how many non-empty subsequences of `nums` have (smallest value + largest value) ≤ `target`, "
            "modulo 1,000,000,007."
        ),
        constraints=("1 ≤ len(nums) ≤ 20,000", "1 ≤ nums[i], target ≤ 10^6"),
        examples=(ex([[3, 5, 6, 7], 9], 4), ex([[3, 3, 6, 8], 10], 6), ex([[2, 3, 3, 4, 6, 7], 12], 61)),
        tests=([[1], 1], [[1], 2], [[5, 2, 4], 7], [[(i * 37) % 1000 + 1 for i in range(20000)], 1000]),
        solve=count_subsequences, brute=slow_subsequences, brute_tests=False, gen=lambda r: [ints(r, 8, 1, 9, n_min=1), r.randint(1, 15)],
    ),
    Spec(
        id="triangle-count", title="Count Possible Triangles", difficulty="advanced", topic="two-pointers",
        tags=(T, "sorting", "geometry"), function="triangle_count", params=("nums",),
        statement="Return how many triples of positions in `nums` hold lengths that can form a triangle (each side shorter than the other two together). Aim for O(n²).",
        constraints=("1 ≤ len(nums) ≤ 1,000", "0 ≤ nums[i] ≤ 1,000"),
        examples=(ex([[2, 2, 3, 4]], 3), ex([[4, 2, 3, 4]], 4)),
        tests=([[1]], [[1, 1, 1]], [[0, 1, 1]], [[(i * 37) % 1000 for i in range(1000)]]),
        solve=triangle_count,
        brute=lambda nums: sum(a + b > c and a + c > b and b + c > a for a, b, c in itertools.combinations(nums, 3)),
        gen=lambda r: [ints(r, 8, 0, 6, n_min=1)],
    ),
    Spec(
        id="shortest-unsorted-run", title="Shortest Run to Sort", difficulty="advanced", topic="two-pointers",
        tags=(T, "sorting", "arrays"), function="shortest_unsorted", params=("nums",),
        statement="Return the length of the shortest run of consecutive values that, once sorted, makes all of `nums` sorted. Aim for O(n).",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[2, 6, 4, 8, 10, 9, 15]], 5), ex([[1, 2, 3, 4]], 0), ex([[1]], 0)),
        tests=([[2, 1]], [[1, 3, 2, 2, 2]], [[1, 2, 4, 5, 3]], [_WAVE]),
        solve=shortest_unsorted, brute=slow_unsorted, gen=lambda r: [ints(r, 9, 0, 6, n_min=1)],
    ),
]
