"""Heaps and priority queues. Slow solutions re-sort or try every order."""

import heapq
import itertools
from collections import Counter, deque
from functools import lru_cache

from tools.coding_bank.kit import grid, ints, word, words
from tools.coding_bank.spec import Spec, ex

T = "heap"


# Beginner


def last_stone(stones):
    heap = [-s for s in stones]
    heapq.heapify(heap)
    while len(heap) > 1:
        a, b = -heapq.heappop(heap), -heapq.heappop(heap)
        if a != b:
            heapq.heappush(heap, -(a - b))
    return -heap[0] if heap else 0


def slow_last_stone(stones):
    stones = list(stones)
    while len(stones) > 1:
        stones.sort()
        a, b = stones.pop(), stones.pop()
        if a != b:
            stones.append(a - b)
    return stones[0] if stones else 0


def k_smallest(nums, k):
    return heapq.nsmallest(k, nums)


class KthLargest:
    def __init__(self, k, nums):
        self.k, self.heap = k, heapq.nlargest(k, nums)
        heapq.heapify(self.heap)

    def add(self, val):
        heapq.heappush(self.heap, val)
        if len(self.heap) > self.k:
            heapq.heappop(self.heap)
        return self.heap[0]


class SlowKth:
    def __init__(self, k, nums):
        self.k, self.nums = k, list(nums)

    def add(self, val):
        self.nums.append(val)
        return sorted(self.nums, reverse=True)[self.k - 1]


def connect_ropes(ropes):
    heapq.heapify(ropes)
    cost = 0
    while len(ropes) > 1:
        joined = heapq.heappop(ropes) + heapq.heappop(ropes)
        cost += joined
        heapq.heappush(ropes, joined)
    return cost


def slow_ropes(ropes):
    @lru_cache(maxsize=None)
    def best(state):
        if len(state) <= 1:
            return 0
        options = []
        for i, j in itertools.combinations(range(len(state)), 2):
            rest = [x for k, x in enumerate(state) if k not in (i, j)]
            joined = state[i] + state[j]
            options.append(joined + best(tuple(sorted(rest + [joined]))))
        return min(options)

    return best(tuple(sorted(ropes)))


def relative_ranks(scores):
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    medals = ["Gold Medal", "Silver Medal", "Bronze Medal"]
    out = [""] * len(scores)
    for place, i in enumerate(order):
        out[i] = medals[place] if place < 3 else str(place + 1)
    return out


# Intermediate


def top_k_words(words_, k):
    counts = Counter(words_)
    return [w for _, w in heapq.nsmallest(k, ((-c, w) for w, c in counts.items()))]


def k_closest(points, k):
    return [list(p) for p in heapq.nsmallest(k, points, key=lambda p: (p[0] ** 2 + p[1] ** 2, p[0], p[1]))]


def least_interval(tasks, n):
    counts = Counter(tasks).values()
    top = max(counts)
    with_top = sum(1 for c in counts if c == top)
    return max(len(tasks), (top - 1) * (n + 1) + with_top)


def slow_interval(tasks, n):
    """Simulate: each slot, run the available task with the most left (or idle)."""
    left, ready_at, time = Counter(tasks), {}, 0
    while sum(left.values()):
        options = [t for t, c in left.items() if c and ready_at.get(t, 0) <= time]
        if options:
            task = max(options, key=lambda t: (left[t], t))
            left[task] -= 1
            ready_at[task] = time + n + 1
        time += 1
    return time


def frequency_sort(s):
    counts = Counter(s)
    return "".join(c * counts[c] for c in sorted(counts, key=lambda c: (-counts[c], c)))


def min_rooms(intervals):
    ends = []
    for start, end in sorted(intervals):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)
        else:
            heapq.heappush(ends, end)
    return len(ends)


def slow_rooms(intervals):
    return max((sum(s <= t < e for s, e in intervals) for t, _ in intervals), default=0)


# Advanced


class MedianFinder:
    def __init__(self):
        self.low, self.high = [], []  # A max-heap (negated) and a min-heap.

    def add_num(self, num):
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def find_median(self):
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2


class SlowMedian:
    def __init__(self):
        self.nums = []

    def add_num(self, num):
        self.nums.append(num)

    def find_median(self):
        s, n = sorted(self.nums), len(self.nums)
        return float(s[n // 2]) if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def window_medians(nums, k):
    from bisect import bisect_left, insort

    window, out = sorted(nums[:k]), []
    for i in range(k, len(nums) + 1):
        out.append(float(window[k // 2]) if k % 2 else (window[k // 2 - 1] + window[k // 2]) / 2)
        if i < len(nums):
            window.pop(bisect_left(window, nums[i - k]))
            insort(window, nums[i])
    return out


def max_capital(k, w, profits, capital):
    projects = sorted(zip(capital, profits))
    heap, i = [], 0
    for _ in range(k):
        while i < len(projects) and projects[i][0] <= w:
            heapq.heappush(heap, -projects[i][1])
            i += 1
        if not heap:
            break
        w -= heapq.heappop(heap)
    return w


def slow_capital(k, w, profits, capital):
    best = w

    def go(done, money, left):
        nonlocal best
        best = max(best, money)
        if left == 0:
            return
        for i in range(len(profits)):
            if i not in done and capital[i] <= money:
                go(done | {i}, money + profits[i], left - 1)

    go(frozenset(), w, k)
    return best


def smallest_range(lists):
    heap = [(row[0], i, 0) for i, row in enumerate(lists)]
    heapq.heapify(heap)
    high = max(row[0] for row in lists)
    best = [heap[0][0], high]
    while True:
        low, i, j = heapq.heappop(heap)
        if high - low < best[1] - best[0] or (high - low == best[1] - best[0] and low < best[0]):
            best = [low, high]
        if j + 1 == len(lists[i]):
            return best
        nxt = lists[i][j + 1]
        high = max(high, nxt)
        heapq.heappush(heap, (nxt, i, j + 1))


def slow_range(lists):
    values = sorted({v for row in lists for v in row})
    best = None
    for a in values:
        for b in values:
            if b >= a and all(any(a <= v <= b for v in row) for row in lists):
                if best is None or (b - a, a) < (best[1] - best[0], best[0]):
                    best = [a, b]
    return best


def swim_time(heights):
    n = len(heights)
    seen, heap = {(0, 0)}, [(heights[0][0], 0, 0)]
    while heap:
        t, r, c = heapq.heappop(heap)
        if (r, c) == (n - 1, n - 1):
            return t
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                seen.add((nr, nc))
                heapq.heappush(heap, (max(t, heights[nr][nc]), nr, nc))
    return -1


def slow_swim(heights):
    n = len(heights)
    for t in range(max(map(max, heights)) + 1):
        if heights[0][0] > t:
            continue
        seen, queue = {(0, 0)}, deque([(0, 0)])
        while queue:
            r, c = queue.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen and heights[nr][nc] <= t:
                    seen.add((nr, nc))
                    queue.append((nr, nc))
        if (n - 1, n - 1) in seen:
            return t
    return -1


def _square(rng):
    n = rng.randint(1, 4)
    cells = rng.sample(range(n * n), n * n)
    return [[cells[r * n + c] for c in range(n)] for r in range(n)]


def _sorted_rows(rng):
    return [sorted(set(ints(rng, 4, -10, 10, n_min=1))) for _ in range(rng.randint(1, 3))]


def _kth_stream(rng):
    k = rng.randint(1, 3)
    start = ints(rng, 4, -9, 9, n_min=max(0, k - 1))
    adds = ints(rng, 8, -9, 9, n_min=1)
    return [["KthLargest"] + ["add"] * len(adds), [[k, start]] + [[a] for a in adds]]


def _median_stream(rng):
    ops, args = ["MedianFinder"], [[]]
    count = 0
    for _ in range(rng.randint(1, 14)):
        if count and rng.random() < 0.4:
            ops.append("find_median")
            args.append([])
        else:
            ops.append("add_num")
            args.append([rng.randint(-20, 20)])
            count += 1
    return [ops, args]


def _projects(rng):
    n = rng.randint(1, 5)
    return [rng.randint(1, n), rng.randint(0, 3), ints(rng, n, 0, 9, n_min=n), ints(rng, n, 0, 8, n_min=n)]


_WAVE = [(i * 7919) % 10007 for i in range(10000)]
_SPIRAL = [[(r * 50 + c) for c in range(50)] for r in range(50)]

SPECS = [
    Spec(
        id="last-stone-weight", title="Smash the Two Heaviest Stones", difficulty="beginner", topic="heap",
        tags=(T, "simulation"), function="last_stone", params=("stones",),
        statement=(
            "Repeatedly take the two heaviest stones, x ≥ y. If they are equal both are destroyed; otherwise "
            "one stone of weight x - y is left. Return the weight of the last stone, or 0 if none is left."
        ),
        constraints=("1 ≤ len(stones) ≤ 10,000", "1 ≤ stones[i] ≤ 1,000"),
        examples=(ex([[2, 7, 4, 1, 8, 1]], 1), ex([[1]], 1)),
        tests=([[3, 3]], [[10, 4]], [[2, 2, 2]], [[v % 1000 + 1 for v in _WAVE]]),
        solve=last_stone, brute=slow_last_stone, gen=lambda r: [ints(r, 8, 1, 20, n_min=1)],
    ),
    Spec(
        id="k-smallest-values", title="The K Smallest Values", difficulty="beginner", topic="heap",
        tags=(T, "sorting"), function="k_smallest", params=("nums", "k"),
        statement="Return the `k` smallest values of `nums` in increasing order. Try a heap rather than sorting everything.",
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000",),
        examples=(ex([[5, 1, 4, 2, 3], 3], [1, 2, 3]), ex([[7, 7, 1], 2], [1, 7])),
        tests=([[1], 1], [[2, 1], 2], [[-1, -1, 0], 2], [_WAVE, 25]),
        solve=k_smallest, brute=lambda nums, k: sorted(nums)[:k],
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 10, n_min=1)),
    ),
    Spec(
        id="kth-largest-in-stream", title="K-th Largest in a Live Leaderboard", difficulty="beginner", topic="heap",
        tags=(T, "design"), kind="design", function="KthLargest", params=("k", "nums"), methods=(("add", ("val",)),),
        statement=(
            "A game's leaderboard shows the k-th highest score. `KthLargest(k, nums)` starts with the scores in "
            "`nums`; `add(val)` adds a score and returns the k-th largest score so far."
        ),
        constraints=("1 ≤ k ≤ 10,000", "there are at least k scores after each add", "up to 10,000 adds"),
        examples=(
            ex([["KthLargest", "add", "add", "add", "add", "add"], [[3, [4, 5, 8, 2]], [3], [5], [10], [9], [4]]],
               [None, 4, 5, 5, 8, 8]),
        ),
        tests=(
            [["KthLargest", "add"], [[1, []], [-3]]],
            [["KthLargest", "add", "add"], [[2, [0]], [-1], [1]]],
            [["KthLargest", "add", "add", "add"], [[1, [5, 5]], [5], [6], [1]]],
            [["KthLargest"] + ["add"] * 5000, [[100, _WAVE[:500]]] + [[v] for v in _WAVE[500:5500]]],
        ),
        solve=KthLargest, brute=SlowKth, gen=_kth_stream,
    ),
    Spec(
        id="connect-ropes", title="Cheapest Way to Join Cables", difficulty="beginner", topic="heap",
        tags=(T, "greedy"), function="connect_ropes", params=("ropes",),
        statement=(
            "Joining two cables of lengths a and b costs a + b and makes one cable of length a + b. Return the "
            "lowest total cost to join all the cables into one."
        ),
        constraints=("1 ≤ len(ropes) ≤ 10,000", "1 ≤ ropes[i] ≤ 1,000"),
        examples=(ex([[4, 3, 2, 6]], 29, "2+3=5, 4+5=9, 6+9=15: 5 + 9 + 15 = 29."), ex([[5]], 0)),
        tests=([[1, 1]], [[1, 2, 3]], [[8, 4, 6, 12]], [[v % 1000 + 1 for v in _WAVE]]),
        solve=connect_ropes, brute=slow_ropes, gen=lambda r: [ints(r, 6, 1, 12, n_min=1)],
    ),
    Spec(
        id="relative-ranks", title="Medals and Ranks", difficulty="beginner", topic="heap",
        tags=(T, "sorting"), function="relative_ranks", params=("scores",),
        statement=(
            "`scores` are distinct. The top three get \"Gold Medal\", \"Silver Medal\" and \"Bronze Medal\"; "
            "everyone else gets their place as a string (\"4\", \"5\", ...). Return each athlete's result, in the "
            "order of `scores`."
        ),
        constraints=("1 ≤ len(scores) ≤ 10,000", "scores are distinct"),
        examples=(ex([[5, 4, 3, 2, 1]], ["Gold Medal", "Silver Medal", "Bronze Medal", "4", "5"]),
                  ex([[10, 3, 8, 9, 4]], ["Gold Medal", "5", "Bronze Medal", "Silver Medal", "4"])),
        tests=([[1]], [[1, 2]], [[3, 1, 2, 4]], [list(dict.fromkeys(_WAVE))]),
        solve=relative_ranks,
        brute=lambda s: [["Gold Medal", "Silver Medal", "Bronze Medal"][p] if p < 3 else str(p + 1)
                         for p in (sum(o > x for o in s) for x in s)],
        gen=lambda r: [r.sample(range(100), r.randint(1, 8))],
    ),
    Spec(
        id="top-k-words", title="Most Searched Dishes", difficulty="intermediate", topic="heap",
        tags=(T, "hashing", "sorting"), function="top_k_words", params=("words", "k"),
        statement=(
            "Given the dish names people searched for, return the `k` most frequent, most frequent first. "
            "Names searched equally often are ordered alphabetically."
        ),
        constraints=("1 ≤ k ≤ number of distinct words", "1 ≤ len(words) ≤ 20,000"),
        examples=(ex([["i", "love", "leetcode", "i", "love", "coding"], 2], ["i", "love"]),
                  ex([["the", "day", "is", "sunny", "the", "the", "the", "sunny", "is", "is"], 4], ["the", "is", "sunny", "day"])),
        tests=([["a"], 1], [["b", "a"], 2], [["x", "y", "x", "y", "z"], 2], [[f"dish{(i * i) % 97}" for i in range(20000)], 10]),
        solve=top_k_words, brute=lambda ws, k: sorted(set(ws), key=lambda w: (-ws.count(w), w))[:k],
        gen=lambda r: (lambda ws: [ws, r.randint(1, len(set(ws)))])(words(r, 8, 2, "abc") or ["a"]),
    ),
    Spec(
        id="k-closest-riders", title="K Riders Closest to the Restaurant", difficulty="intermediate", topic="heap",
        tags=(T, "sorting", "geometry"), function="k_closest", params=("points", "k"),
        statement=(
            "A restaurant is at (0, 0) and `points` are delivery riders' positions. Return the `k` closest riders "
            "by straight-line distance, closest first. Break ties by smaller x, then smaller y."
        ),
        constraints=("1 ≤ k ≤ len(points) ≤ 10,000", "-10,000 ≤ x, y ≤ 10,000"),
        examples=(ex([[[1, 3], [-2, 2]], 1], [[-2, 2]], "√8 is less than √10."), ex([[[3, 3], [5, -1], [-2, 4]], 2], [[3, 3], [-2, 4]])),
        tests=([[[0, 0]], 1], [[[1, 0], [0, 1], [-1, 0]], 2], [[[2, 2], [2, 2]], 1], [[[v % 200 - 100, (v * 3) % 200 - 100] for v in _WAVE], 50]),
        solve=k_closest, brute=lambda pts, k: sorted(pts, key=lambda p: (p[0] ** 2 + p[1] ** 2, p[0], p[1]))[:k],
        gen=lambda r: (lambda pts: [pts, r.randint(1, len(pts))])([[r.randint(-4, 4), r.randint(-4, 4)] for _ in range(r.randint(1, 7))]),
    ),
    Spec(
        id="task-scheduler", title="CPU Task Scheduler", difficulty="intermediate", topic="heap",
        tags=(T, "greedy", "counting"), function="least_interval", params=("tasks", "n"),
        statement=(
            "Each task (a capital letter) takes one time unit. Two runs of the same task must be at least `n` "
            "units apart; the CPU may idle. Return the fewest time units needed to run every task."
        ),
        constraints=("1 ≤ len(tasks) ≤ 10,000", "0 ≤ n ≤ 100"),
        examples=(ex([["A", "A", "A", "B", "B", "B"], 2], 8, "A B idle A B idle A B."), ex([["A", "C", "A", "B", "D", "B"], 1], 6)),
        tests=([["A"], 5], [["A", "A"], 0], [["A", "A", "A", "B"], 3], [[chr(65 + (i * i) % 26) for i in range(10000)], 30]),
        solve=least_interval, brute=slow_interval, gen=lambda r: [list(word(r, 8, "ABC", n_min=1)), r.randint(0, 3)],
    ),
    Spec(
        id="sort-by-frequency", title="Sort Characters by How Often They Appear", difficulty="intermediate",
        topic="heap", tags=(T, "hashing", "sorting"), function="frequency_sort", params=("s",),
        statement=(
            "Rearrange `s` so the most frequent characters come first, each character's copies together. "
            "Characters that appear equally often go in character order (by code point)."
        ),
        constraints=("1 ≤ len(s) ≤ 500,000",),
        examples=(ex(["tree"], "eert"), ex(["Aabb"], "bbAa", "'A' sorts before 'a'.")),
        tests=(["a"], ["ba"], ["cccaaa"], ["".join("abcdefghij"[(i * i) % 10] for i in range(20000))]),
        solve=frequency_sort, brute=lambda s: "".join(sorted(s, key=lambda c: (-s.count(c), c))),
        gen=lambda r: [word(r, 10, "abcA", n_min=1)],
    ),
    Spec(
        id="riders-needed-at-once", title="Most Deliveries at the Same Time", difficulty="intermediate", topic="heap",
        tags=(T, "intervals", "sorting"), function="min_rooms", params=("intervals",),
        statement=(
            "Each delivery runs over `[start, end)` minutes. Return the fewest riders needed so that each rider "
            "does one delivery at a time (a delivery ending at t frees its rider for one starting at t)."
        ),
        constraints=("1 ≤ len(intervals) ≤ 10,000", "0 ≤ start < end ≤ 10^6"),
        examples=(ex([[[0, 30], [5, 10], [15, 20]]], 2), ex([[[7, 10], [2, 4]]], 1)),
        tests=([[[1, 2]]], [[[1, 5], [5, 9]]], [[[1, 5], [2, 6], [3, 7]]], [[[v, v + 500] for v in _WAVE]]),
        solve=min_rooms, brute=slow_rooms,
        gen=lambda r: [[(lambda s: [s, s + r.randint(1, 6)])(r.randint(0, 10)) for _ in range(r.randint(1, 7))]],
    ),
    Spec(
        id="median-of-a-stream", title="Median of a Live Stream", difficulty="advanced", topic="heap",
        tags=(T, "design", "two heaps"), kind="design", function="MedianFinder", params=(),
        methods=(("add_num", ("num",)), ("find_median", ())),
        statement=(
            "Ride prices stream in. `add_num(num)` adds a price; `find_median()` returns the median of all prices "
            "so far (the mean of the two middle values when there is an even number). Both should be fast: aim "
            "for O(log n) per add."
        ),
        constraints=("-10^5 ≤ num ≤ 10^5", "find_median is only called after an add", "up to 50,000 calls"),
        examples=(
            ex([["MedianFinder", "add_num", "add_num", "find_median", "add_num", "find_median"], [[], [1], [2], [], [3], []]],
               [None, None, None, 1.5, None, 2.0]),
        ),
        tests=(
            [["MedianFinder", "add_num", "find_median"], [[], [-5], []]],
            [["MedianFinder", "add_num", "add_num", "find_median"], [[], [2], [2], []]],
            [["MedianFinder", "add_num", "add_num", "add_num", "find_median"], [[], [5], [-1], [3], []]],
            [["MedianFinder"] + ["add_num", "find_median"] * 4000, [[]] + [a for v in _WAVE[:4000] for a in ([v], [])]],
        ),
        solve=MedianFinder, brute=SlowMedian, gen=_median_stream,
    ),
    Spec(
        id="sliding-window-median", title="Median of Every Window", difficulty="advanced", topic="heap",
        tags=(T, "sliding window", "sorting"), function="window_medians", params=("nums", "k"),
        statement="Return the median of each window of `k` consecutive values of `nums`, from left to right.",
        constraints=("1 ≤ k ≤ len(nums) ≤ 10,000",),
        examples=(ex([[1, 3, -1, -3, 5, 3, 6, 7], 3], [1, -1, -1, 3, 5, 6]), ex([[1, 2, 3, 4], 2], [1.5, 2.5, 3.5])),
        tests=([[5], 1], [[2, 2], 2], [[1, 4, 2, 3], 4], [_WAVE, 501]),
        solve=window_medians,
        brute=lambda nums, k: [
            (lambda w: float(w[k // 2]) if k % 2 else (w[k // 2 - 1] + w[k // 2]) / 2)(sorted(nums[i:i + k]))
            for i in range(len(nums) - k + 1)
        ],
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 9, -9, 9, n_min=1)),
    ),
    Spec(
        id="maximize-capital", title="Pick Projects to Grow Capital", difficulty="advanced", topic="heap",
        tags=(T, "greedy", "sorting"), function="max_capital", params=("k", "w", "profits", "capital"),
        statement=(
            "You start with capital `w` and may finish at most `k` different projects, one at a time. Project i "
            "needs capital[i] to start (it is not spent) and adds profits[i] when done. Return the most capital "
            "you can end with."
        ),
        constraints=("1 ≤ k ≤ 10^5", "1 ≤ len(profits) = len(capital) ≤ 10^5", "0 ≤ w, profits[i], capital[i] ≤ 10^9"),
        examples=(ex([2, 0, [1, 2, 3], [0, 1, 1]], 4, "Do project 0 (capital 1), then project 2 (capital 4)."),
                  ex([3, 0, [1, 2, 3], [0, 1, 2]], 6)),
        tests=([1, 0, [5], [1]], [1, 1, [5], [1]], [2, 1, [1, 2, 3], [1, 1, 2]], [500, 0, [v % 100 for v in _WAVE], [v % 5000 for v in _WAVE]]),
        solve=max_capital, brute=slow_capital, brute_tests=False, gen=_projects,
    ),
    Spec(
        id="smallest-covering-range", title="Smallest Range Covering Every List", difficulty="advanced", topic="heap",
        tags=(T, "sliding window", "sorting"), function="smallest_range", params=("lists",),
        statement=(
            "Each of the k lists is sorted. Return the smallest range [a, b] that contains at least one number "
            "from every list. A range is smaller if b - a is smaller, or if it is equally wide and starts lower."
        ),
        constraints=("1 ≤ k ≤ 3,500", "1 ≤ len(lists[i]) ≤ 50"),
        examples=(ex([[[4, 10, 15, 24, 26], [0, 9, 12, 20], [5, 18, 22, 30]]], [20, 24]), ex([[[1, 2, 3], [1, 2, 3], [1, 2, 3]]], [1, 1])),
        tests=([[[5]]], [[[1], [10]]], [[[1, 5], [2, 6], [8, 9]]], [[sorted({(r * 37 + c * 11) % 997 for c in range(50)}) for r in range(300)]]),
        solve=smallest_range, brute=slow_range, gen=lambda r: [_sorted_rows(r)],
    ),
    Spec(
        id="swim-in-rising-water", title="Earliest Time to Cross a Flooding Grid", difficulty="advanced", topic="heap",
        tags=(T, "graphs", "shortest path", "binary search"), function="swim_time", params=("heights",),
        statement=(
            "`heights` is an n × n grid holding every number from 0 to n² - 1 once. At time t the water level is t, "
            "and you can move between neighbouring cells (up, down, left, right) whose heights are both ≤ t. "
            "Return the earliest t at which you can get from the top-left to the bottom-right cell."
        ),
        constraints=("1 ≤ n ≤ 50",),
        examples=(ex([[[0, 2], [1, 3]]], 3), ex([[[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]], 16)),
        tests=([[[0]]], [[[3, 2], [0, 1]]], [[[0, 1, 2], [5, 4, 3], [6, 7, 8]]], [_SPIRAL]),
        solve=swim_time, brute=slow_swim, gen=lambda r: [_square(r)],
    ),
]
