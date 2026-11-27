"""Dynamic programming (more of them; the first ones are in core.py). Slow solutions search exhaustively."""

import itertools
from functools import lru_cache

from tools.coding_bank.kit import ints, word
from tools.coding_bank.spec import Spec, ex

T = "dynamic programming"


def climb_stairs(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def slow_climb(n):
    @lru_cache(maxsize=None)
    def ways(left):
        return 1 if left == 0 else ways(left - 1) + (ways(left - 2) if left >= 2 else 0)

    return ways(n)


def rob(nums):
    take = skip = 0
    for n in nums:
        take, skip = skip + n, max(take, skip)
    return max(take, skip)


def slow_rob(nums):
    return max(
        sum(nums[i] for i in chosen)
        for size in range(len(nums) + 1)
        for chosen in itertools.combinations(range(len(nums)), size)
        if all(b - a > 1 for a, b in zip(chosen, chosen[1:]))
    )


def min_cost_stairs(cost):
    a = b = 0
    for c in cost:
        a, b = b, min(a, b) + c
    return min(a, b)


def slow_min_cost(cost):
    @lru_cache(maxsize=None)
    def best(i):
        if i >= len(cost):
            return 0
        return cost[i] + min(best(i + 1), best(i + 2))

    return min(best(0), best(1))


def tribonacci(n):
    a, b, c = 0, 1, 1
    for _ in range(n):
        a, b, c = b, c, a + b + c
    return a


def pascal_row(row):
    out = [1]
    for k in range(row):
        out.append(out[-1] * (row - k) // (k + 1))
    return out


def slow_pascal(row):
    current = [1]
    for _ in range(row):
        current = [1] + [a + b for a, b in zip(current, current[1:])] + [1]
    return current


def paths_with_obstacles(grid):
    cols = len(grid[0])
    ways = [0] * cols
    ways[0] = 1
    for row in grid:
        for c in range(cols):
            if row[c] == 1:
                ways[c] = 0
            elif c:
                ways[c] += ways[c - 1]
    return ways[-1]


def slow_paths(grid):
    rows, cols = len(grid), len(grid[0])

    def go(r, c):
        if r >= rows or c >= cols or grid[r][c] == 1:
            return 0
        if (r, c) == (rows - 1, cols - 1):
            return 1
        return go(r + 1, c) + go(r, c + 1)

    return go(0, 0)


def lcs(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def slow_lcs(a, b):
    subs = {"".join(c) for size in range(len(a) + 1) for c in itertools.combinations(a, size)}
    return max(len(s) for s in subs if _is_subsequence(s, b))


def _is_subsequence(s, t):
    it = iter(t)
    return all(c in it for c in s)


def knapsack(weights, values, capacity):
    best = [0] * (capacity + 1)
    for w, v in zip(weights, values):
        for cap in range(capacity, w - 1, -1):
            best[cap] = max(best[cap], best[cap - w] + v)
    return best[capacity]


def slow_knapsack(weights, values, capacity):
    return max(
        sum(values[i] for i in chosen)
        for size in range(len(weights) + 1)
        for chosen in itertools.combinations(range(len(weights)), size)
        if sum(weights[i] for i in chosen) <= capacity
    )


def burst_balloons(nums):
    vals = [1] + nums + [1]
    n = len(vals)
    best = [[0] * n for _ in range(n)]
    for width in range(2, n):
        for left in range(n - width):
            right = left + width
            best[left][right] = max(
                vals[left] * vals[k] * vals[right] + best[left][k] + best[k][right] for k in range(left + 1, right)
            )
    return best[0][n - 1]


def slow_burst(nums):
    @lru_cache(maxsize=None)
    def go(left):
        if not left:
            return 0
        values = [1, *left, 1]
        return max(values[i] * values[i + 1] * values[i + 2] + go(left[:i] + left[i + 1:]) for i in range(len(left)))

    return go(tuple(nums))


def distinct_subsequences(s, t):
    ways = [1] + [0] * len(t)
    for c in s:
        for j in range(len(t), 0, -1):
            if t[j - 1] == c:
                ways[j] += ways[j - 1]
    return ways[-1]


def slow_distinct(s, t):
    return sum("".join(s[i] for i in idx) == t for idx in itertools.combinations(range(len(s)), len(t)))


def _obstacle_grid(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    return [[[1 if rng.random() < 0.25 else 0 for _ in range(cols)] for _ in range(rows)]]


def _knapsack(rng):
    n = rng.randint(1, 6)
    return [ints(rng, n, 1, 8, n_min=n), ints(rng, n, 0, 20, n_min=n), rng.randint(0, 20)]


SPECS = [
    Spec(
        id="climbing-stairs", title="Ways to Climb the Stairs", difficulty="beginner", topic="dynamic-programming",
        tags=(T, "fibonacci"), function="climb_stairs", params=("n",),
        statement="You climb a staircase of `n` steps, 1 or 2 steps at a time. Return how many different ways there are to reach the top.",
        constraints=("1 ≤ n ≤ 90",),
        examples=(ex([2], 2), ex([3], 3, "1+1+1, 1+2, 2+1.")),
        tests=([1], [5], [10], [90]),
        solve=climb_stairs, brute=slow_climb, gen=lambda r: [r.randint(1, 40)],
    ),
    Spec(
        id="house-robber", title="Collect From Houses That Are Not Neighbours", difficulty="beginner",
        topic="dynamic-programming", tags=(T, "arrays"), function="rob", params=("nums",),
        statement="nums[i] is the money in house i along a street. You may not take from two neighbouring houses. Return the most you can collect.",
        constraints=("1 ≤ len(nums) ≤ 20,000", "0 ≤ nums[i] ≤ 400"),
        examples=(ex([[1, 2, 3, 1]], 4), ex([[2, 7, 9, 3, 1]], 12)),
        tests=([[5]], [[1, 9]], [[2, 1, 1, 2]], [[(i * 37) % 401 for i in range(20000)]]),
        solve=rob, brute=slow_rob, gen=lambda r: [ints(r, 9, 0, 9, n_min=1)],
    ),
    Spec(
        id="min-cost-stairs", title="Cheapest Way Up the Stairs", difficulty="beginner", topic="dynamic-programming",
        tags=(T, "arrays"), function="min_cost_stairs", params=("cost",),
        statement=(
            "Stepping on step i costs cost[i]; from it you may climb 1 or 2 steps. You may start on step 0 or step 1. "
            "Return the cheapest cost to get past the last step."
        ),
        constraints=("2 ≤ len(cost) ≤ 20,000", "0 ≤ cost[i] ≤ 999"),
        examples=(ex([[10, 15, 20]], 15), ex([[1, 100, 1, 1, 1, 100, 1, 1, 100, 1]], 6)),
        tests=([[0, 0]], [[5, 1]], [[1, 2, 3]], [[(i * 37) % 1000 for i in range(20000)]]),
        solve=min_cost_stairs, brute=slow_min_cost, brute_tests=False, gen=lambda r: [ints(r, 9, 0, 9, n_min=2)],
    ),
    Spec(
        id="tribonacci", title="The N-th Tribonacci Number", difficulty="beginner", topic="dynamic-programming",
        tags=(T, "math"), function="tribonacci", params=("n",),
        statement="T0 = 0, T1 = 1, T2 = 1, and each next term is the sum of the three before it. Return Tn.",
        constraints=("0 ≤ n ≤ 37",),
        examples=(ex([4], 4), ex([25], 1389537)),
        tests=([0], [1], [2], [37]),
        solve=tribonacci,
        brute=lambda n: (lambda t: t[n])(
            (lambda seq: [seq.append(seq[-1] + seq[-2] + seq[-3]) or seq for _ in range(40)][-1])([0, 1, 1])),
        gen=lambda r: [r.randint(0, 37)],
    ),
    Spec(
        id="pascal-row", title="A Row of Pascal's Triangle", difficulty="beginner", topic="dynamic-programming",
        tags=(T, "math"), function="pascal_row", params=("row",),
        statement="Return row `row` (counting from 0) of Pascal's triangle, where each value is the sum of the two above it.",
        constraints=("0 ≤ row ≤ 60",),
        examples=(ex([3], [1, 3, 3, 1]), ex([0], [1])),
        tests=([1], [4], [10], [60]),
        solve=pascal_row, brute=slow_pascal, gen=lambda r: [r.randint(0, 30)],
    ),
    Spec(
        id="paths-around-obstacles", title="Paths Through a Grid With Obstacles", difficulty="intermediate",
        topic="dynamic-programming", tags=(T, "matrix"), function="paths_with_obstacles", params=("grid",),
        statement=(
            "A robot starts at the top-left of `grid` and moves only right or down to the bottom-right. Cells with 1 "
            "are blocked. Return how many different paths there are."
        ),
        constraints=("1 ≤ rows, columns ≤ 100", "the answer fits in 64 bits"),
        examples=(ex([[[0, 0, 0], [0, 1, 0], [0, 0, 0]]], 2), ex([[[0, 1], [0, 0]]], 1)),
        tests=([[[0]]], [[[1]]], [[[0, 0], [1, 0]]], [[[0] * 30 for _ in range(30)]]),
        solve=paths_with_obstacles, brute=slow_paths, brute_tests=False, gen=_obstacle_grid,
    ),
    Spec(
        id="longest-common-subsequence", title="Longest Common Subsequence", difficulty="intermediate",
        topic="dynamic-programming", tags=(T, "strings"), function="lcs", params=("a", "b"),
        statement="Return the length of the longest sequence of characters that is a subsequence of both `a` and `b`.",
        constraints=("1 ≤ len(a), len(b) ≤ 1,000",),
        examples=(ex(["abcde", "ace"], 3), ex(["abc", "def"], 0)),
        tests=(["a", "a"], ["ab", "ba"], ["bsbininm", "jmjkbkjkv"], ["".join("abcd"[(i * i) % 4] for i in range(1000)), "".join("abcd"[(i * 3) % 4] for i in range(1000))]),
        solve=lcs, brute=slow_lcs, brute_tests=False, gen=lambda r: [word(r, 7, "abc", n_min=1), word(r, 7, "abc", n_min=1)],
    ),
    Spec(
        id="knapsack", title="Pack the Most Value", difficulty="intermediate", topic="dynamic-programming",
        tags=(T, "knapsack"), function="knapsack", params=("weights", "values", "capacity"),
        statement=(
            "Item i weighs weights[i] and is worth values[i]. Each item can be packed at most once, and the bag holds "
            "at most `capacity` weight. Return the most value you can pack."
        ),
        constraints=("1 ≤ n ≤ 200", "1 ≤ weights[i] ≤ 1,000", "0 ≤ capacity ≤ 10,000"),
        examples=(ex([[1, 3, 4, 5], [1, 4, 5, 7], 7], 9, "Weights 3 + 4."), ex([[5], [10], 4], 0)),
        tests=([[1], [1], 1], [[2, 2], [3, 4], 3], [[1, 2, 3], [6, 10, 12], 5], [[(i * 37) % 1000 + 1 for i in range(200)], [(i * 101) % 500 for i in range(200)], 10000]),
        solve=knapsack, brute=slow_knapsack, brute_tests=False, gen=_knapsack,
    ),
    Spec(
        id="burst-balloons", title="Burst Balloons for the Most Coins", difficulty="advanced",
        topic="dynamic-programming", tags=(T, "interval dp"), function="burst_balloons", params=("nums",),
        statement=(
            "Balloons in a row show numbers. Bursting a balloon earns left × it × right, where left and right are its "
            "current neighbours (1 if there is none); then the neighbours become adjacent. Return the most coins from "
            "bursting them all."
        ),
        constraints=("1 ≤ len(nums) ≤ 300", "0 ≤ nums[i] ≤ 100"),
        examples=(ex([[3, 1, 5, 8]], 167), ex([[1, 5]], 10)),
        tests=([[7]], [[0, 0]], [[2, 3]], [[(i * 37) % 101 for i in range(120)]]),
        solve=burst_balloons, brute=slow_burst, brute_tests=False, gen=lambda r: [ints(r, 6, 0, 9, n_min=1)],
    ),
    Spec(
        id="distinct-subsequences", title="Ways to Spell T Inside S", difficulty="advanced",
        topic="dynamic-programming", tags=(T, "strings"), function="distinct_subsequences", params=("s", "t"),
        statement="Return how many different ways `t` can be picked out of `s` as a subsequence (choosing different positions).",
        constraints=("1 ≤ len(s), len(t) ≤ 1,000", "the answer fits in 64 bits"),
        examples=(ex(["rabbbit", "rabbit"], 3), ex(["babgbag", "bag"], 5)),
        tests=(["a", "b"], ["aa", "a"], ["aaa", "aa"], ["".join("ab"[(i * i) % 2] for i in range(200)), "abba"]),
        solve=distinct_subsequences, brute=slow_distinct, brute_tests=False,
        gen=lambda r: [word(r, 9, "ab", n_min=1), word(r, 3, "ab", n_min=1)],
    ),
]
