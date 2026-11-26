"""Prefix sums and difference arrays. Slow solutions add up every range directly."""

import itertools
from bisect import bisect_left, bisect_right, insort
from collections import Counter

from tools.coding_bank.kit import ints
from tools.coding_bank.spec import Spec, ex

T = "prefix sums"


def _prefix(nums):
    out = [0]
    for n in nums:
        out.append(out[-1] + n)
    return out


def _ranges(nums):
    return [(i, j) for i in range(len(nums)) for j in range(i + 1, len(nums) + 1)]


# Beginner


class NumArray:
    def __init__(self, nums):
        self.prefix = _prefix(nums)

    def sum_range(self, left, right):
        return self.prefix[right + 1] - self.prefix[left]


class SlowNumArray:
    def __init__(self, nums):
        self.nums = nums

    def sum_range(self, left, right):
        return sum(self.nums[left:right + 1])


def pivot_index(nums):
    total, left = sum(nums), 0
    for i, n in enumerate(nums):
        if left == total - left - n:
            return i
        left += n
    return -1


def highest_altitude(gain):
    return max(_prefix(gain))


def side_differences(nums):
    total, left, out = sum(nums), 0, []
    for n in nums:
        out.append(abs(left - (total - left - n)))
        left += n
    return out


def min_start_value(nums):
    return max(1, 1 - min(_prefix(nums)[1:]))


def slow_start(nums):
    start = 1
    while True:
        total, ok = start, True
        for n in nums:
            total += n
            if total < 1:
                ok = False
                break
        if ok:
            return start
        start += 1


def _range_queries(rng):
    nums = ints(rng, 8, -9, 9, n_min=1)
    queries = []
    for _ in range(rng.randint(1, 6)):
        a, b = sorted(rng.randrange(len(nums)) for _ in range(2))
        queries.append([a, b])
    return [["NumArray"] + ["sum_range"] * len(queries), [[nums]] + queries]


# Intermediate


def divisible_subarrays(nums, k):
    seen, total, count = Counter({0: 1}), 0, 0
    for n in nums:
        total = (total + n) % k
        count += seen[total]
        seen[total] += 1
    return count


def equal_zeros_ones(nums):
    first, total, best = {0: -1}, 0, 0
    for i, n in enumerate(nums):
        total += 1 if n else -1
        if total in first:
            best = max(best, i - first[total])
        else:
            first[total] = i
    return best


class NumMatrix:
    def __init__(self, matrix):
        rows, cols = len(matrix), len(matrix[0])
        self.p = [[0] * (cols + 1) for _ in range(rows + 1)]
        for r in range(rows):
            for c in range(cols):
                self.p[r + 1][c + 1] = matrix[r][c] + self.p[r][c + 1] + self.p[r + 1][c] - self.p[r][c]

    def sum_region(self, row1, col1, row2, col2):
        p = self.p
        return p[row2 + 1][col2 + 1] - p[row1][col2 + 1] - p[row2 + 1][col1] + p[row1][col1]


class SlowMatrix:
    def __init__(self, matrix):
        self.m = matrix

    def sum_region(self, row1, col1, row2, col2):
        return sum(self.m[r][c] for r in range(row1, row2 + 1) for c in range(col1, col2 + 1))


def multiple_of_k_run(nums, k):
    first, total = {0: -1}, 0
    for i, n in enumerate(nums):
        total = (total + n) % k
        if total in first:
            if i - first[total] >= 2:
                return True
        else:
            first[total] = i
    return False


def flight_bookings(bookings, n):
    diff = [0] * (n + 1)
    for first, last, seats in bookings:
        diff[first - 1] += seats
        diff[last] -= seats
    return _prefix(diff)[1:n + 1]


def slow_bookings(bookings, n):
    seats = [0] * n
    for first, last, count in bookings:
        for flight in range(first, last + 1):
            seats[flight - 1] += count
    return seats


def _matrix_queries(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    matrix = [[rng.randint(-5, 5) for _ in range(cols)] for _ in range(rows)]
    queries = []
    for _ in range(rng.randint(1, 5)):
        r1, r2 = sorted(rng.randrange(rows) for _ in range(2))
        c1, c2 = sorted(rng.randrange(cols) for _ in range(2))
        queries.append([r1, c1, r2, c2])
    return [["NumMatrix"] + ["sum_region"] * len(queries), [[matrix]] + queries]


def _bookings(rng):
    n = rng.randint(1, 8)
    out = []
    for _ in range(rng.randint(1, 5)):
        a, b = sorted(rng.randint(1, n) for _ in range(2))
        out.append([a, b, rng.randint(1, 20)])
    return [out, n]


# Advanced


def count_range_sums(nums, lower, upper):
    seen, count = [0], 0
    total = 0
    for n in nums:
        total += n
        count += bisect_right(seen, total - lower) - bisect_left(seen, total - upper)
        insort(seen, total)
    return count


def max_rectangle_at_most(matrix, k):
    rows, cols = len(matrix), len(matrix[0])
    best = float("-inf")
    for top in range(rows):
        column = [0] * cols
        for bottom in range(top, rows):
            for c in range(cols):
                column[c] += matrix[bottom][c]
            seen, total = [0], 0
            for value in column:
                total += value
                i = bisect_left(seen, total - k)
                if i < len(seen):
                    best = max(best, total - seen[i])
                insort(seen, total)
    return best


def _rect_sums(matrix):
    rows, cols = len(matrix), len(matrix[0])
    for r1 in range(rows):
        for r2 in range(r1, rows):
            for c1 in range(cols):
                for c2 in range(c1, cols):
                    yield sum(matrix[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1))


def submatrices_summing_to(matrix, target):
    rows, cols = len(matrix), len(matrix[0])
    count = 0
    for top in range(rows):
        column = [0] * cols
        for bottom in range(top, rows):
            for c in range(cols):
                column[c] += matrix[bottom][c]
            seen, total = Counter({0: 1}), 0
            for value in column:
                total += value
                count += seen[total - target]
                seen[total] += 1
    return count


def two_runs(nums, first_len, second_len):
    p = _prefix(nums)

    def best(a, b):
        top, result = 0, 0
        for end in range(a + b, len(nums) + 1):
            top = max(top, p[end - b] - p[end - b - a])
            result = max(result, top + p[end] - p[end - b])
        return result

    return max(best(first_len, second_len), best(second_len, first_len))


def slow_two_runs(nums, first_len, second_len):
    best = 0
    for i in range(len(nums) - first_len + 1):
        for j in range(len(nums) - second_len + 1):
            if i + first_len <= j or j + second_len <= i:
                best = max(best, sum(nums[i:i + first_len]) + sum(nums[j:j + second_len]))
    return best


def min_increments(target):
    return sum(max(0, b - a) for a, b in zip([0] + target, target))


def slow_increments(target):
    """Recursively: raise the whole range to its minimum, then solve each part between the minimums."""
    def solve(values, base):
        if not values:
            return 0
        low = min(values)
        total, part = low - base, []
        for v in values + [low]:
            if v == low:
                total += solve(part, low)
                part = []
            else:
                part.append(v)
        return total

    return solve(list(target), 0)


def _two_runs_case(rng):
    nums = ints(rng, 9, 0, 9, n_min=2)
    a = rng.randint(1, len(nums) - 1)
    return [nums, a, rng.randint(1, len(nums) - a)]


_WAVE = [(i * 7919) % 10007 - 5000 for i in range(10000)]
_GRID = [[(r * 31 + c * 17) % 21 - 10 for c in range(40)] for r in range(40)]

SPECS = [
    Spec(
        id="range-sum-query", title="Answer Many Range Sums", difficulty="beginner", topic="prefix-sums",
        tags=(T, "design"), kind="design", function="NumArray", params=("nums",), methods=(("sum_range", ("left", "right")),),
        statement=(
            "`NumArray(nums)` takes a fixed list. Each `sum_range(left, right)` returns nums[left] + … + nums[right]. "
            "There are many queries, so each should take O(1) time."
        ),
        constraints=("1 ≤ len(nums) ≤ 10,000", "0 ≤ left ≤ right < len(nums)", "up to 10,000 queries"),
        examples=(ex([["NumArray", "sum_range", "sum_range", "sum_range"], [[[-2, 0, 3, -5, 2, -1]], [0, 2], [2, 5], [0, 5]]],
                     [None, 1, -1, -3]),),
        tests=(
            [["NumArray", "sum_range"], [[[5]], [0, 0]]],
            [["NumArray", "sum_range", "sum_range"], [[[1, 2]], [1, 1], [0, 1]]],
            [["NumArray", "sum_range"], [[[-1, -1, -1]], [0, 2]]],
            [["NumArray"] + ["sum_range"] * 5000, [[_WAVE]] + [[i, 9999 - i] for i in range(5000)]],
        ),
        solve=NumArray, brute=SlowNumArray, gen=_range_queries,
    ),
    Spec(
        id="pivot-index", title="Balance Point of a List", difficulty="beginner", topic="prefix-sums",
        tags=(T, "arrays"), function="pivot_index", params=("nums",),
        statement=(
            "Return the leftmost index where the sum of the values to its left equals the sum of the values to its "
            "right (an empty side sums to 0), or -1 if there is none."
        ),
        constraints=("1 ≤ len(nums) ≤ 10,000",),
        examples=(ex([[1, 7, 3, 6, 5, 6]], 3), ex([[1, 2, 3]], -1), ex([[2, 1, -1]], 0)),
        tests=([[0]], [[1, -1, 5]], [[-1, -1, 0, 1, 1, 0]], [_WAVE]),
        solve=pivot_index,
        brute=lambda nums: next((i for i in range(len(nums)) if sum(nums[:i]) == sum(nums[i + 1:])), -1),
        gen=lambda r: [ints(r, 8, -3, 3, n_min=1)],
    ),
    Spec(
        id="highest-altitude", title="Highest Point of a Ride", difficulty="beginner", topic="prefix-sums",
        tags=(T, "arrays"), function="highest_altitude", params=("gain",),
        statement="A cyclist starts at altitude 0; gain[i] is the change over leg i. Return the highest altitude reached.",
        constraints=("1 ≤ len(gain) ≤ 10,000",),
        examples=(ex([[-5, 1, 5, 0, -7]], 1), ex([[-4, -3, -2, -1, 4, 3, 2]], 0)),
        tests=([[3]], [[-3]], [[1, -1, 1]], [_WAVE]),
        solve=highest_altitude, brute=lambda g: max([0] + [sum(g[:i]) for i in range(1, len(g) + 1)]),
        gen=lambda r: [ints(r, 8, -5, 5, n_min=1)],
    ),
    Spec(
        id="left-right-difference", title="Difference Between Left and Right Sums", difficulty="beginner",
        topic="prefix-sums", tags=(T, "arrays"), function="side_differences", params=("nums",),
        statement="For each index, return |sum of the values to its left − sum of the values to its right|.",
        constraints=("1 ≤ len(nums) ≤ 10,000",),
        examples=(ex([[10, 4, 8, 3]], [15, 1, 11, 22]), ex([[1]], [0])),
        tests=([[2, 2]], [[-1, 0, 1]], [[5, 1, 5]], [_WAVE]),
        solve=side_differences, brute=lambda nums: [abs(sum(nums[:i]) - sum(nums[i + 1:])) for i in range(len(nums))],
        gen=lambda r: [ints(r, 8, n_min=1)],
    ),
    Spec(
        id="min-start-value", title="Smallest Starting Balance", difficulty="beginner", topic="prefix-sums",
        tags=(T, "arrays"), function="min_start_value", params=("nums",),
        statement=(
            "A wallet starts with a positive balance and then receives nums[0], nums[1], … in turn. Return the "
            "smallest starting balance for which the balance never drops below 1."
        ),
        constraints=("1 ≤ len(nums) ≤ 10,000", "-100 ≤ nums[i] ≤ 100"),
        examples=(ex([[-3, 2, -3, 4, 2]], 5), ex([[1, 2]], 1), ex([[1, -2, -3]], 5)),
        tests=([[0]], [[-1]], [[5, -10, 5]], [[(v % 201) - 100 for v in _WAVE]]),
        solve=min_start_value, brute=slow_start, brute_tests=False, gen=lambda r: [ints(r, 8, -5, 5, n_min=1)],
    ),
    Spec(
        id="sums-divisible-by-k", title="Runs With a Sum Divisible by K", difficulty="intermediate", topic="prefix-sums",
        tags=(T, "hashing", "math"), function="divisible_subarrays", params=("nums", "k"),
        statement="Return how many non-empty runs of consecutive values in `nums` have a sum divisible by `k`.",
        constraints=("1 ≤ len(nums) ≤ 20,000", "2 ≤ k ≤ 10,000"),
        examples=(ex([[4, 5, 0, -2, -3, 1], 5], 7), ex([[5], 9], 0)),
        tests=([[0], 2], [[-1, 1], 2], [[2, 2, 2], 2], [_WAVE, 7]),
        solve=divisible_subarrays, brute=lambda nums, k: sum(sum(nums[i:j]) % k == 0 for i, j in _ranges(nums)),
        gen=lambda r: [ints(r, 8, -9, 9, n_min=1), r.randint(2, 6)],
    ),
    Spec(
        id="equal-zeros-and-ones", title="Longest Run With Equal 0s and 1s", difficulty="intermediate",
        topic="prefix-sums", tags=(T, "hashing"), function="equal_zeros_ones", params=("nums",),
        statement="`nums` holds only 0s and 1s. Return the length of the longest run of consecutive values with as many 0s as 1s.",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[0, 1]], 2), ex([[0, 1, 1, 1, 1, 1, 0, 0, 0]], 6)),
        tests=([[0]], [[1, 1]], [[0, 0, 1, 0, 1, 1]], [[(i * i) % 2 for i in range(20000)]]),
        solve=equal_zeros_ones,
        brute=lambda nums: max([j - i for i, j in _ranges(nums) if nums[i:j].count(0) == nums[i:j].count(1)], default=0),
        gen=lambda r: [ints(r, 10, 0, 1, n_min=1)],
    ),
    Spec(
        id="range-sum-2d", title="Answer Many Rectangle Sums", difficulty="intermediate", topic="prefix-sums",
        tags=(T, "matrix", "design"), kind="design", function="NumMatrix", params=("matrix",),
        methods=(("sum_region", ("row1", "col1", "row2", "col2")),),
        statement=(
            "`NumMatrix(matrix)` takes a fixed grid. Each `sum_region(row1, col1, row2, col2)` returns the sum of the "
            "rectangle with those top-left and bottom-right corners (inclusive), in O(1) time."
        ),
        constraints=("1 ≤ rows, columns ≤ 200", "up to 10,000 queries"),
        examples=(
            ex([["NumMatrix", "sum_region", "sum_region", "sum_region"],
                [[[[3, 0, 1, 4, 2], [5, 6, 3, 2, 1], [1, 2, 0, 1, 5], [4, 1, 0, 1, 7], [1, 0, 3, 0, 5]]],
                 [2, 1, 4, 3], [1, 1, 2, 2], [1, 2, 2, 4]]],
               [None, 8, 11, 12]),
        ),
        tests=(
            [["NumMatrix", "sum_region"], [[[[7]]], [0, 0, 0, 0]]],
            [["NumMatrix", "sum_region", "sum_region"], [[[[1, 2], [3, 4]]], [0, 0, 1, 1], [1, 0, 1, 1]]],
            [["NumMatrix", "sum_region"], [[[[-1, -2, -3]]], [0, 1, 0, 2]]],
            [["NumMatrix"] + ["sum_region"] * 2000, [[_GRID]] + [[i % 20, i % 13, 20 + i % 20, 13 + i % 27] for i in range(2000)]],
        ),
        solve=NumMatrix, brute=SlowMatrix, gen=_matrix_queries,
    ),
    Spec(
        id="multiple-of-k-run", title="A Run Summing to a Multiple of K", difficulty="intermediate",
        topic="prefix-sums", tags=(T, "hashing", "math"), function="multiple_of_k_run", params=("nums", "k"),
        statement="Return true if some run of at least two consecutive values has a sum that is a multiple of `k` (0 counts).",
        constraints=("1 ≤ len(nums) ≤ 20,000", "0 ≤ nums[i] ≤ 10^9", "1 ≤ k ≤ 2^31 - 1"),
        examples=(ex([[23, 2, 4, 6, 7], 6], True, "2 + 4 = 6."), ex([[23, 2, 6, 4, 7], 13], False)),
        tests=([[5], 5], [[0, 0], 1], [[1, 0], 2], [[(i * 37) % 1000 + 1 for i in range(20000)], 1_000_003]),
        solve=multiple_of_k_run,
        brute=lambda nums, k: any(sum(nums[i:j]) % k == 0 for i, j in _ranges(nums) if j - i >= 2),
        gen=lambda r: [ints(r, 7, 0, 9, n_min=1), r.randint(1, 7)],
    ),
    Spec(
        id="flight-seat-bookings", title="Seats Booked on Each Flight", difficulty="intermediate", topic="prefix-sums",
        tags=(T, "difference array"), function="flight_bookings", params=("bookings", "n"),
        statement=(
            "An airline runs flights 1 to `n`. Each [first, last, seats] booking reserves `seats` seats on every "
            "flight from first to last. Return the total seats booked on each flight. Aim for O(n + bookings)."
        ),
        constraints=("1 ≤ n ≤ 20,000", "1 ≤ len(bookings) ≤ 20,000", "1 ≤ first ≤ last ≤ n"),
        examples=(ex([[[1, 2, 10], [2, 3, 20], [2, 5, 25]], 5], [10, 55, 45, 25, 25]), ex([[[1, 2, 10], [2, 2, 15]], 2], [10, 25])),
        tests=([[[1, 1, 5]], 1], [[[1, 3, 1]], 3], [[[2, 2, 4], [1, 3, 1]], 4], [[[i % 1000 + 1, i % 1000 + 1000, 7] for i in range(20000)], 2000]),
        solve=flight_bookings, brute=slow_bookings, gen=_bookings,
    ),
    Spec(
        id="count-range-sums", title="Count Runs With a Sum in a Range", difficulty="advanced", topic="prefix-sums",
        tags=(T, "binary search", "divide and conquer"), function="count_range_sums", params=("nums", "lower", "upper"),
        statement=(
            "Return how many runs of consecutive values in `nums` have a sum between `lower` and `upper` "
            "(inclusive). Aim for O(n log n)."
        ),
        constraints=("1 ≤ len(nums) ≤ 10,000", "-2^31 ≤ nums[i] ≤ 2^31 - 1", "lower ≤ upper"),
        examples=(ex([[-2, 5, -1], -2, 2], 3), ex([[0], 0, 0], 1)),
        tests=([[5], 0, 4], [[1, 1], 2, 2], [[-1, 1, -1], 0, 0], [_WAVE, -1000, 1000]),
        solve=count_range_sums, brute=lambda nums, lo, hi: sum(lo <= sum(nums[i:j]) <= hi for i, j in _ranges(nums)),
        gen=lambda r: (lambda a, b: [ints(r, 8, -5, 5, n_min=1), min(a, b), max(a, b)])(r.randint(-6, 6), r.randint(-6, 6)),
    ),
    Spec(
        id="max-rectangle-at-most-k", title="Largest Rectangle Sum No More Than K", difficulty="advanced",
        topic="prefix-sums", tags=(T, "matrix", "binary search"), function="max_rectangle_at_most", params=("matrix", "k"),
        statement=(
            "Return the largest sum of any rectangle of cells in `matrix` that is no more than `k`. Such a rectangle "
            "always exists."
        ),
        constraints=("1 ≤ rows, columns ≤ 100", "-100 ≤ matrix[i][j] ≤ 100"),
        examples=(ex([[[1, 0, 1], [0, -2, 3]], 2], 2), ex([[[2, 2, -1]], 3], 3)),
        tests=([[[5]], 5], [[[5, -1]], 4], [[[1, 2], [3, 4]], 6], [_GRID, 15]),
        solve=max_rectangle_at_most, brute=lambda m, k: max(s for s in _rect_sums(m) if s <= k),
        gen=lambda r: (lambda m: [m, min(_rect_sums(m)) + r.randint(0, 6)])(
            [[r.randint(-5, 5) for _ in range(3)] for _ in range(r.randint(1, 3))]),
    ),
    Spec(
        id="submatrices-summing-to", title="Count Rectangles With a Target Sum", difficulty="advanced",
        topic="prefix-sums", tags=(T, "matrix", "hashing"), function="submatrices_summing_to", params=("matrix", "target"),
        statement="Return how many rectangles of cells in `matrix` (any size, at least one cell) have values summing to `target`.",
        constraints=("1 ≤ rows, columns ≤ 100",),
        examples=(ex([[[0, 1, 0], [1, 1, 1], [0, 1, 0]], 0], 4, "The four corner zeros."), ex([[[1, -1], [-1, 1]], 0], 5)),
        tests=([[[0]], 0], [[[1]], 0], [[[2, 2]], 2], [_GRID, 0]),
        solve=submatrices_summing_to, brute=lambda m, t: sum(s == t for s in _rect_sums(m)),
        gen=lambda r: [[[r.randint(-2, 2) for _ in range(3)] for _ in range(r.randint(1, 3))], r.randint(-2, 2)],
    ),
    Spec(
        id="two-non-overlapping-runs", title="Best Two Separate Runs", difficulty="advanced", topic="prefix-sums",
        tags=(T, "dynamic programming", "sliding window"), function="two_runs", params=("nums", "first_len", "second_len"),
        statement=(
            "Choose two runs of consecutive values that do not overlap, one of length `first_len` and one of length "
            "`second_len` (in either order). Return the largest total of the two runs."
        ),
        constraints=("2 ≤ first_len + second_len ≤ len(nums) ≤ 10,000", "0 ≤ nums[i] ≤ 1,000"),
        examples=(ex([[0, 6, 5, 2, 2, 5, 1, 9, 4], 1, 2], 20, "[9] and [6, 5]."), ex([[3, 8, 1, 3, 2, 1, 8, 9, 0], 3, 2], 29)),
        tests=([[1, 2], 1, 1], [[5, 1, 5], 1, 1], [[1, 2, 3, 4], 2, 2], [[v % 1001 for v in _WAVE], 400, 700]),
        solve=two_runs, brute=slow_two_runs, gen=_two_runs_case,
    ),
    Spec(
        id="min-range-increments", title="Fewest Range Increments to Build a Profile", difficulty="advanced",
        topic="prefix-sums", tags=(T, "greedy", "difference array"), function="min_increments", params=("target",),
        statement=(
            "Start with a list of zeros as long as `target`. One operation adds 1 to every value in a run of "
            "consecutive positions. Return the fewest operations that turn the zeros into `target`."
        ),
        constraints=("1 ≤ len(target) ≤ 20,000", "1 ≤ target[i] ≤ 10^5"),
        examples=(ex([[1, 2, 3, 2, 1]], 3), ex([[3, 1, 1, 2]], 4), ex([[3, 1, 5, 4, 2]], 7)),
        tests=([[1]], [[5, 5]], [[1, 5, 1]], [[v % 1000 + 1 for v in _WAVE]]),
        solve=min_increments, brute=slow_increments, brute_tests=False, gen=lambda r: [ints(r, 8, 1, 6, n_min=1)],
    ),
]
