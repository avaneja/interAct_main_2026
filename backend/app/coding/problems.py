"""The coding problem bank: original problems, written for InterAct.

Every problem is a function to write (LeetCode-style signature, not stdin), so
the browser can call it with each test's arguments and send back the results.
Each one has a reference solution here, on the server only: the expected output
of every test is computed from it, so a test can never have a wrong answer
typed in by hand. Tests are checked by tests/test_coding_bank.py.

Statements are our own wording. Problems from LeetCode, GeeksforGeeks or
CodeChef are not copied (their terms forbid it); the report links similar
practice problems on Codeforces through its official API instead.
"""

import heapq
import json
import re
from bisect import bisect_left
from collections import Counter, deque
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any

from app.models.enums import Difficulty

B, I, A = Difficulty.BEGINNER, Difficulty.INTERMEDIATE, Difficulty.ADVANCED


@dataclass(frozen=True)
class Example:
    args: list[Any]
    explanation: str | None = None


@dataclass(frozen=True)
class Problem:
    id: str
    title: str
    difficulty: Difficulty
    tags: tuple[str, ...]
    function: str  # The Python name; JavaScript uses the camelCase form.
    params: tuple[str, ...]
    statement: str
    constraints: tuple[str, ...]
    examples: tuple[Example, ...]
    hidden: tuple[list[Any], ...]  # Arguments only; expected outputs come from `reference`.
    reference: Callable[..., Any] = field(repr=False)

    @property
    def js_function(self) -> str:
        head, *rest = self.function.split("_")
        return head + "".join(part.capitalize() for part in rest)

    def starter(self, language: str) -> str:
        if language == "python":
            return f"def {self.function}({', '.join(self.params)}):\n    # Write your solution here\n    pass\n"
        names = [_camel(p) for p in self.params]
        return f"function {self.js_function}({', '.join(names)}) {{\n  // Write your solution here\n}}\n"

    def expected(self, args: list[Any]) -> Any:
        return self.reference(*json.loads(json.dumps(args)))

    @cached_property
    def hidden_expected(self) -> list[Any]:
        return [canonical(self.expected(args)) for args in self.hidden]


def _camel(name: str) -> str:
    head, *rest = name.split("_")
    return head + "".join(part.capitalize() for part in rest)


def canonical(value: Any) -> str:
    """A value as comparable JSON: 2.0 and 2 are the same, tuples are lists, True stays true (not 1)."""
    def norm(v: Any) -> Any:
        if isinstance(v, bool) or v is None or isinstance(v, str):
            return v
        if isinstance(v, int):
            return v
        if isinstance(v, float):
            return int(v) if v.is_integer() else round(v, 6)
        if isinstance(v, list | tuple):
            return [norm(x) for x in v]
        if isinstance(v, dict):
            return {str(k): norm(x) for k, x in v.items()}
        raise TypeError(f"not a JSON value: {type(v).__name__}")

    return json.dumps(norm(value), separators=(",", ":"), sort_keys=True)


# Reference solutions


def _pair_with_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return [seen[target - n], i]
        seen.setdefault(n, i)
    return []


def _reverse_words(sentence):
    return " ".join(reversed(sentence.split()))


def _is_palindrome(text):
    kept = [c.lower() for c in text if c.isalnum()]
    return kept == kept[::-1]


def _second_largest(nums):
    distinct = sorted(set(nums))
    return distinct[-2] if len(distinct) >= 2 else None


def _running_sum(nums):
    out, total = [], 0
    for n in nums:
        total += n
        out.append(total)
    return out


def _first_unique(s):
    counts = Counter(s)
    return next((i for i, c in enumerate(s) if counts[c] == 1), -1)


def _balanced_brackets(s):
    pairs, stack = {")": "(", "]": "[", "}": "{"}, []
    for c in s:
        if c in "([{":
            stack.append(c)
        elif c in pairs:
            if not stack or stack.pop() != pairs[c]:
                return False
    return not stack


def _merge_sorted(a, b):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    return out + a[i:] + b[j:]


def _zeros_to_end(nums):
    kept = [n for n in nums if n != 0]
    return kept + [0] * (len(nums) - len(kept))


def _same_letters(a, b):
    return Counter(a.lower()) == Counter(b.lower())


def _best_single_trade(prices):
    best, low = 0, float("inf")
    for p in prices:
        low = min(low, p)
        best = max(best, p - low)
    return best


def _count_digits_sum(n):
    total = 0
    while n:
        total += n % 10
        n //= 10
    return total


def _longest_distinct_run(s):
    last, start, best = {}, 0, 0
    for i, c in enumerate(s):
        if last.get(c, -1) >= start:
            start = last[c] + 1
        last[c] = i
        best = max(best, i - start + 1)
    return best


def _group_by_letters(words):
    groups: dict[str, list[str]] = {}
    for w in words:
        groups.setdefault("".join(sorted(w)), []).append(w)
    return list(groups.values())


def _merge_ranges(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def _find_in_rotated(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        elif nums[mid] < target <= nums[hi]:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def _kth_largest(nums, k):
    return heapq.nlargest(k, nums)[-1]


def _products_of_others(nums):
    n = len(nums)
    out = [1] * n
    left = 1
    for i in range(n):
        out[i] = left
        left *= nums[i]
    right = 1
    for i in range(n - 1, -1, -1):
        out[i] *= right
        right *= nums[i]
    return out


def _best_stretch(nums):
    best = current = nums[0]
    for n in nums[1:]:
        current = max(n, current + n)
        best = max(best, current)
    return best


def _count_islands(grid):
    rows = [list(r) for r in grid]
    h, w = len(rows), len(rows[0]) if rows else 0
    count = 0
    for r in range(h):
        for c in range(w):
            if rows[r][c] == "1":
                count += 1
                stack = [(r, c)]
                rows[r][c] = "0"
                while stack:
                    y, x = stack.pop()
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w and rows[ny][nx] == "1":
                            rows[ny][nx] = "0"
                            stack.append((ny, nx))
    return count


def _most_frequent(nums, k):
    counts = Counter(nums)
    return sorted(counts, key=lambda n: (-counts[n], n))[:k]


def _days_until_warmer(temps):
    out, stack = [0] * len(temps), []
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            out[j] = i - j
        stack.append(i)
    return out


def _count_primes_below(n):
    if n < 3:
        return 0
    sieve = bytearray([1]) * n
    sieve[0] = sieve[1] = 0
    for i in range(2, int(n**0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = bytearray(len(range(i * i, n, i)))
    return sum(sieve)


def _fewest_coins(coins, amount):
    best = [0] + [amount + 1] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                best[a] = min(best[a], best[a - c] + 1)
    return best[amount] if best[amount] <= amount else -1


def _longest_rising(nums):
    tails = []
    for n in nums:
        i = bisect_left(tails, n)
        if i == len(tails):
            tails.append(n)
        else:
            tails[i] = n
    return len(tails)


def _edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _shortest_grid_path(grid):
    h, w = len(grid), len(grid[0])
    if grid[0][0] == "#" or grid[h - 1][w - 1] == "#":
        return -1
    dist = {(0, 0): 0}
    queue = deque([(0, 0)])
    while queue:
        y, x = queue.popleft()
        if (y, x) == (h - 1, w - 1):
            return dist[(y, x)]
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and grid[ny][nx] == "." and (ny, nx) not in dist:
                dist[(ny, nx)] = dist[(y, x)] + 1
                queue.append((ny, nx))
    return -1


def _can_finish(n, prerequisites):
    needs = [0] * n
    unlocks: list[list[int]] = [[] for _ in range(n)]
    for course, before in prerequisites:
        needs[course] += 1
        unlocks[before].append(course)
    ready = deque(i for i in range(n) if needs[i] == 0)
    done = 0
    while ready:
        c = ready.popleft()
        done += 1
        for nxt in unlocks[c]:
            needs[nxt] -= 1
            if needs[nxt] == 0:
                ready.append(nxt)
    return done == n


def _trapped_water(heights):
    lo, hi, left_max, right_max, total = 0, len(heights) - 1, 0, 0, 0
    while lo < hi:
        if heights[lo] < heights[hi]:
            left_max = max(left_max, heights[lo])
            total += left_max - heights[lo]
            lo += 1
        else:
            right_max = max(right_max, heights[hi])
            total += right_max - heights[hi]
            hi -= 1
    return total


def _smallest_window(s, t):
    if not t:
        return ""
    need, missing = Counter(t), len(t)
    start, best = 0, (0, float("inf"))
    for end, c in enumerate(s):
        if need[c] > 0:
            missing -= 1
        need[c] -= 1
        if missing == 0:
            while need[s[start]] < 0:
                need[s[start]] += 1
                start += 1
            if end - start < best[1] - best[0]:
                best = (start, end)
            need[s[start]] += 1
            missing += 1
            start += 1
    return "" if best[1] == float("inf") else s[best[0] : best[1] + 1]


def _can_split_into_words(s, words):
    known = set(words)
    ok = [True] + [False] * len(s)
    for end in range(1, len(s) + 1):
        ok[end] = any(ok[start] and s[start:end] in known for start in range(end))
    return ok[-1]


def _signal_time(n, edges, source):
    graph: dict[int, list[tuple[int, int]]] = {}
    for u, v, w in edges:
        graph.setdefault(u, []).append((v, w))
    dist = {source: 0}
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in graph.get(u, []):
            if d + w < dist.get(v, float("inf")):
                dist[v] = d + w
                heapq.heappush(heap, (d + w, v))
    return max(dist.values()) if len(dist) == n else -1


def _longest_mirror(s):
    best = s[:1]
    for center in range(len(s)):
        for lo, hi in ((center, center), (center, center + 1)):
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
                lo -= 1
                hi += 1
            if hi - lo - 1 > len(best):
                best = s[lo + 1 : hi]
    return best


def _window_maximums(nums, k):
    window: deque[int] = deque()
    out = []
    for i, n in enumerate(nums):
        while window and nums[window[-1]] <= n:
            window.pop()
        window.append(i)
        if window[0] <= i - k:
            window.popleft()
        if i >= k - 1:
            out.append(nums[window[0]])
    return out


def _subarrays_summing_to(nums, k):
    seen, total, count = Counter({0: 1}), 0, 0
    for n in nums:
        total += n
        count += seen[total - k]
        seen[total] += 1
    return count


def _largest_rectangle(heights):
    stack, best = [], 0
    for i, h in enumerate([*heights, 0]):
        start = i
        while stack and stack[-1][1] >= h:
            start, height = stack.pop()
            best = max(best, height * (i - start))
        stack.append((start, h))
    return best


def _is_power_of_two(n):
    return n > 0 and n & (n - 1) == 0


def _spiral_order(matrix):
    out = []
    rows = [list(r) for r in matrix]
    while rows:
        out.extend(rows.pop(0))
        rows = [list(r) for r in zip(*rows)][::-1]
    return out


# Larger inputs, built once, so slow (quadratic) solutions are noticed.
_BIG = list(range(1, 20_001))
_WAVE = [(i * 7919) % 10_007 - 5_000 for i in range(20_000)]


PROBLEMS: tuple[Problem, ...] = (
    # Beginner
    Problem(
        id="pair-with-sum", title="Pair With a Target Sum", difficulty=B, tags=("arrays", "hashing"),
        function="pair_with_sum", params=("nums", "target"),
        statement=(
            "Given a list of integers `nums` and an integer `target`, return the positions `[i, j]` (with i < j) "
            "of two numbers that add up to `target`. Exactly one such pair exists."
        ),
        constraints=("2 ≤ len(nums) ≤ 20,000", "-10^9 ≤ nums[i], target ≤ 10^9"),
        examples=(Example([[3, 8, 11, 5], 13], "8 + 5 = 13, at positions 1 and 3."), Example([[4, 4], 8])),
        hidden=([[1, 2, 3, 9], 12], [[-5, 10, 2, 7], 5], [[0, 6, 0], 0], [_BIG, 39_999]),
        reference=_pair_with_sum,
    ),
    Problem(
        id="reverse-words", title="Reverse the Words", difficulty=B, tags=("strings",),
        function="reverse_words", params=("sentence",),
        statement=(
            "Return the words of `sentence` in reverse order, separated by single spaces. Words are separated by "
            "one or more spaces, and the result has no leading or trailing spaces."
        ),
        constraints=("0 ≤ len(sentence) ≤ 10,000",),
        examples=(Example(["practice makes progress"]), Example(["  two   spaces  "])),
        hidden=(["one"], [""], ["a b c d e"], ["   "], ["Hello,  world!"]),
        reference=_reverse_words,
    ),
    Problem(
        id="clean-palindrome", title="Palindrome After Cleaning", difficulty=B, tags=("strings", "two pointers"),
        function="is_palindrome", params=("text",),
        statement=(
            "Return true if `text` reads the same forwards and backwards once you ignore every character that is not "
            "a letter or digit, and ignore upper and lower case."
        ),
        constraints=("0 ≤ len(text) ≤ 20,000",),
        examples=(Example(["Never odd or even."]), Example(["Interview"])),
        hidden=([""], ["a"], ["No 'x' in Nixon"], ["12321"], ["ab"], ["Was it a car or a cat I saw?"]),
        reference=_is_palindrome,
    ),
    Problem(
        id="second-largest", title="Second Largest Value", difficulty=B, tags=("arrays",),
        function="second_largest", params=("nums",),
        statement=(
            "Return the second largest distinct value in `nums`. If there is no second distinct value, return "
            "null (None in Python)."
        ),
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(Example([[4, 9, 2, 9, 7]], "The distinct values are 2, 4, 7 and 9, so the answer is 7."), Example([[5, 5]])),
        hidden=([[1]], [[-3, -1, -2]], [[2, 1]], [[0, 0, 0, 1]], [_BIG]),
        reference=_second_largest,
    ),
    Problem(
        id="running-total", title="Running Total", difficulty=B, tags=("arrays",),
        function="running_sum", params=("nums",),
        statement="Return a list where position i holds the sum of `nums[0]` through `nums[i]`.",
        constraints=("0 ≤ len(nums) ≤ 20,000",),
        examples=(Example([[2, 5, -1, 4]]),),
        hidden=([[]], [[7]], [[0, 0, 0]], [[-1, -2, -3]], [_BIG[:1000]]),
        reference=_running_sum,
    ),
    Problem(
        id="first-unique", title="First Character That Appears Once", difficulty=B, tags=("strings", "hashing"),
        function="first_unique", params=("s",),
        statement="Return the position of the first character in `s` that appears exactly once, or -1 if there is none.",
        constraints=("0 ≤ len(s) ≤ 20,000", "s contains lowercase letters"),
        examples=(Example(["swiss"], "'w' at position 1 is the first character that appears once."), Example(["aabb"])),
        hidden=([""], ["z"], ["abcabcd"], ["leetle"], ["a" * 5000 + "b"]),
        reference=_first_unique,
    ),
    Problem(
        id="balanced-brackets", title="Balanced Brackets", difficulty=B, tags=("stack", "strings"),
        function="balanced_brackets", params=("s",),
        statement=(
            "`s` contains the brackets ( ) [ ] { } and possibly other characters. Return true if every bracket is "
            "closed by the matching bracket in the right order."
        ),
        constraints=("0 ≤ len(s) ≤ 20,000",),
        examples=(Example(["{a[b](c)}"]), Example(["(]"])),
        hidden=([""], ["(("], ["())"], ["([{}])[]"], ["x(y]z)"], ["(" * 5000 + ")" * 5000]),
        reference=_balanced_brackets,
    ),
    Problem(
        id="merge-sorted", title="Merge Two Sorted Lists", difficulty=B, tags=("two pointers", "sorting"),
        function="merge_sorted", params=("a", "b"),
        statement="`a` and `b` are sorted in increasing order. Return one sorted list with every value from both.",
        constraints=("0 ≤ len(a), len(b) ≤ 10,000",),
        examples=(Example([[1, 4, 9], [2, 3, 10]]),),
        hidden=([[], []], [[1], []], [[], [5]], [[1, 1, 2], [1, 3]], [[-5, 0], [-6, 7]]),
        reference=_merge_sorted,
    ),
    Problem(
        id="zeros-to-end", title="Move Zeros to the End", difficulty=B, tags=("arrays", "two pointers"),
        function="zeros_to_end", params=("nums",),
        statement="Return `nums` with every 0 moved to the end, keeping the other values in their original order.",
        constraints=("0 ≤ len(nums) ≤ 20,000",),
        examples=(Example([[0, 3, 0, 1, 7]]),),
        hidden=([[]], [[0]], [[1, 2]], [[0, 0, 1]], [[5, 0, -2, 0, 0, 9]]),
        reference=_zeros_to_end,
    ),
    Problem(
        id="same-letters", title="Same Letters", difficulty=B, tags=("hashing", "strings"),
        function="same_letters", params=("a", "b"),
        statement=(
            "Return true if `b` uses exactly the same letters as `a`, the same number of times each, ignoring "
            "upper and lower case (an anagram)."
        ),
        constraints=("0 ≤ len(a), len(b) ≤ 20,000",),
        examples=(Example(["Listen", "Silent"]), Example(["apple", "paper"])),
        hidden=(["", ""], ["a", "aa"], ["Dormitory", "dirtyroom"], ["abc", "abd"]),
        reference=_same_letters,
    ),
    Problem(
        id="best-single-trade", title="Best Single Trade", difficulty=B, tags=("arrays", "greedy"),
        function="best_single_trade", params=("prices",),
        statement=(
            "`prices[i]` is a share price on day i. Buy on one day and sell on a later day. Return the largest "
            "profit you can make, or 0 if no trade makes a profit."
        ),
        constraints=("1 ≤ len(prices) ≤ 20,000",),
        examples=(Example([[8, 2, 6, 1, 4]], "Buy at 2, sell at 6."), Example([[9, 7, 3]])),
        hidden=([[5]], [[1, 2]], [[3, 3, 3]], [[2, 9, 1, 10]], [_WAVE]),
        reference=_best_single_trade,
    ),
    Problem(
        id="power-of-two", title="Power of Two", difficulty=B, tags=("bit manipulation", "math"),
        function="is_power_of_two", params=("n",),
        statement="Return true if the integer `n` is a power of two (1, 2, 4, 8, ...).",
        constraints=("-2^31 ≤ n ≤ 2^31 - 1",),
        examples=(Example([16]), Example([12])),
        hidden=([1], [0], [-8], [1024], [1023], [2**30]),
        reference=_is_power_of_two,
    ),
    # Intermediate
    Problem(
        id="longest-distinct-run", title="Longest Run Without Repeats", difficulty=I, tags=("sliding window", "strings"),
        function="longest_distinct_run", params=("s",),
        statement="Return the length of the longest stretch of consecutive characters in `s` with no character repeated.",
        constraints=("0 ≤ len(s) ≤ 20,000",),
        examples=(Example(["abcabcbb"], "'abc' is the longest stretch."), Example(["bbbb"])),
        hidden=([""], ["a"], ["pwwkew"], ["dvdf"], ["abba"], ["abcdefghij" * 1000]),
        reference=_longest_distinct_run,
    ),
    Problem(
        id="group-by-letters", title="Group Words by Their Letters", difficulty=I, tags=("hashing", "strings"),
        function="group_by_letters", params=("words",),
        statement=(
            "Group the words that use exactly the same letters. Return the groups in the order their first word "
            "appears, with the words in each group in their original order."
        ),
        constraints=("0 ≤ len(words) ≤ 5,000", "words are lowercase"),
        examples=(Example([["eat", "tea", "tan", "ate", "nat", "bat"]]),),
        hidden=([[]], [["a"]], [["", ""]], [["abc", "bca", "xyz", "cab", "zyx"]]),
        reference=_group_by_letters,
    ),
    Problem(
        id="merge-ranges", title="Merge Overlapping Ranges", difficulty=I, tags=("intervals", "sorting"),
        function="merge_ranges", params=("intervals",),
        statement=(
            "Each item of `intervals` is `[start, end]`. Merge every pair of ranges that overlap or touch, and return "
            "the merged ranges sorted by start."
        ),
        constraints=("0 ≤ len(intervals) ≤ 10,000", "start ≤ end"),
        examples=(Example([[[1, 3], [8, 10], [2, 6]]], "[1, 3] and [2, 6] overlap, so they become [1, 6]."),),
        hidden=([[]], [[[4, 5]]], [[[1, 4], [4, 5]]], [[[5, 6], [1, 10]]], [[[3, 3], [1, 2], [2, 3]]]),
        reference=_merge_ranges,
    ),
    Problem(
        id="find-in-rotated", title="Search a Rotated Sorted List", difficulty=I, tags=("binary search", "arrays"),
        function="find_in_rotated", params=("nums", "target"),
        statement=(
            "`nums` is a list of distinct integers sorted in increasing order and then rotated (for example "
            "[4, 5, 6, 1, 2, 3]). Return the position of `target`, or -1. Aim for O(log n) time."
        ),
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(Example([[4, 5, 6, 1, 2, 3], 2]), Example([[4, 5, 6, 1, 2, 3], 7])),
        hidden=([[1], 1], [[1], 0], [[3, 1], 1], [[5, 1, 3], 5], [_BIG[9000:] + _BIG[:9000], 4500]),
        reference=_find_in_rotated,
    ),
    Problem(
        id="kth-largest", title="K-th Largest Value", difficulty=I, tags=("sorting", "heap"),
        function="kth_largest", params=("nums", "k"),
        statement="Return the k-th largest value in `nums` (counting repeated values separately).",
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000",),
        examples=(Example([[3, 2, 1, 5, 6, 4], 2]), Example([[3, 2, 3, 1, 2, 4, 5, 5, 6], 4])),
        hidden=([[1], 1], [[2, 1], 2], [[-1, -1], 1], [_WAVE, 100]),
        reference=_kth_largest,
    ),
    Problem(
        id="products-of-others", title="Product of All Others", difficulty=I, tags=("arrays",),
        function="products_of_others", params=("nums",),
        statement=(
            "Return a list where position i holds the product of every value in `nums` except `nums[i]`, "
            "without using division."
        ),
        constraints=("2 ≤ len(nums) ≤ 10,000", "every product fits in a 32-bit integer"),
        examples=(Example([[1, 2, 3, 4]]), Example([[-1, 1, 0, -3, 3]])),
        hidden=([[2, 3]], [[0, 0]], [[5, 0, 2]], [[1] * 1000]),
        reference=_products_of_others,
    ),
    Problem(
        id="best-stretch", title="Best Consecutive Stretch", difficulty=I, tags=("dynamic programming", "arrays"),
        function="best_stretch", params=("nums",),
        statement="Return the largest sum of a non-empty run of consecutive values in `nums`.",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(Example([[-2, 1, -3, 4, -1, 2, 1, -5, 4]], "4 + -1 + 2 + 1 = 6."),),
        hidden=([[-3]], [[-3, -1, -2]], [[5, 4, -1, 7, 8]], [[0]], [_WAVE]),
        reference=_best_stretch,
    ),
    Problem(
        id="count-islands", title="Count the Islands", difficulty=I, tags=("graphs", "matrix"),
        function="count_islands", params=("grid",),
        statement=(
            "`grid` is a list of equal-length strings of '1' (land) and '0' (water). Land cells touching up, "
            "down, left or right form one island. Return the number of islands."
        ),
        constraints=("1 ≤ rows, columns ≤ 200",),
        examples=(Example([["11000", "11000", "00100", "00011"]]),),
        hidden=([["0"]], [["1"]], [["101", "010", "101"]], [["111", "101", "111"]], [["10" * 100] * 200]),
        reference=_count_islands,
    ),
    Problem(
        id="most-frequent", title="Most Frequent Values", difficulty=I, tags=("hashing", "sorting"),
        function="most_frequent", params=("nums", "k"),
        statement=(
            "Return the k values that appear most often in `nums`, most frequent first. When two values appear "
            "equally often, the smaller value comes first."
        ),
        constraints=("1 ≤ k ≤ number of distinct values", "1 ≤ len(nums) ≤ 20,000"),
        examples=(Example([[1, 1, 1, 2, 2, 3], 2]),),
        hidden=([[7], 1], [[4, 4, 5, 5, 6], 2], [[3, 2, 1], 3], [[i % 50 for i in range(5000)] + [7], 3]),
        reference=_most_frequent,
    ),
    Problem(
        id="days-until-warmer", title="Days Until Warmer", difficulty=I, tags=("stack", "arrays"),
        function="days_until_warmer", params=("temps",),
        statement=(
            "`temps[i]` is the temperature on day i. For each day, return how many days you wait for a strictly "
            "warmer day, or 0 if none comes."
        ),
        constraints=("1 ≤ len(temps) ≤ 20,000",),
        examples=(Example([[73, 74, 75, 71, 69, 72, 76, 73]]),),
        hidden=([[30]], [[30, 40, 50]], [[50, 40, 30]], [[5, 5, 6]], [list(range(20_000, 0, -1))]),
        reference=_days_until_warmer,
    ),
    Problem(
        id="count-primes", title="Count Primes Below N", difficulty=I, tags=("math",),
        function="count_primes_below", params=("n",),
        statement="Return how many prime numbers are strictly less than `n`.",
        constraints=("0 ≤ n ≤ 1,000,000",),
        examples=(Example([10], "2, 3, 5 and 7."),),
        hidden=([0], [2], [3], [100], [1_000_000]),
        reference=_count_primes_below,
    ),
    Problem(
        id="fewest-coins", title="Fewest Coins", difficulty=I, tags=("dynamic programming",),
        function="fewest_coins", params=("coins", "amount"),
        statement=(
            "Return the fewest coins from `coins` (each value can be used any number of times) that add up to "
            "`amount`, or -1 if it cannot be made."
        ),
        constraints=("1 ≤ len(coins) ≤ 12", "0 ≤ amount ≤ 10,000"),
        examples=(Example([[1, 2, 5], 11], "5 + 5 + 1."), Example([[2], 3])),
        hidden=([[1], 0], [[2, 5, 10], 7], [[3, 7], 5], [[186, 419, 83, 408], 6249]),
        reference=_fewest_coins,
    ),
    Problem(
        id="spiral-order", title="Read a Grid in a Spiral", difficulty=I, tags=("matrix", "arrays"),
        function="spiral_order", params=("matrix",),
        statement=(
            "Return the values of the rectangular grid `matrix` in clockwise spiral order, starting at the top-left."
        ),
        constraints=("1 ≤ rows, columns ≤ 100",),
        examples=(Example([[[1, 2, 3], [4, 5, 6], [7, 8, 9]]]),),
        hidden=([[[1]]], [[[1, 2, 3, 4]]], [[[1], [2], [3]]], [[[1, 2], [3, 4], [5, 6]]]),
        reference=_spiral_order,
    ),
    # Advanced
    Problem(
        id="longest-rising", title="Longest Rising Subsequence", difficulty=A, tags=("dynamic programming", "binary search"),
        function="longest_rising", params=("nums",),
        statement=(
            "Return the length of the longest strictly increasing subsequence of `nums` (values kept in order, not "
            "necessarily next to each other). Aim for O(n log n)."
        ),
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(Example([[10, 9, 2, 5, 3, 7, 101, 18]], "2, 3, 7, 18."),),
        hidden=([[1]], [[5, 5, 5]], [[0, 1, 0, 3, 2, 3]], [[3, 2, 1]], [_WAVE]),
        reference=_longest_rising,
    ),
    Problem(
        id="edit-distance", title="Edit Distance", difficulty=A, tags=("dynamic programming", "strings"),
        function="edit_distance", params=("a", "b"),
        statement=(
            "Return the fewest single-character insertions, deletions and replacements that turn `a` into `b`."
        ),
        constraints=("0 ≤ len(a), len(b) ≤ 500",),
        examples=(Example(["horse", "ros"]), Example(["intention", "execution"])),
        hidden=(["", ""], ["", "abc"], ["same", "same"], ["kitten", "sitting"], ["ab" * 200, "ba" * 200]),
        reference=_edit_distance,
    ),
    Problem(
        id="shortest-grid-path", title="Shortest Path Through a Maze", difficulty=A, tags=("graphs", "matrix"),
        function="shortest_grid_path", params=("grid",),
        statement=(
            "`grid` is a list of equal-length strings of '.' (open) and '#' (wall). Moving up, down, left or right, "
            "return the fewest steps from the top-left cell to the bottom-right cell, or -1 if it cannot be reached."
        ),
        constraints=("1 ≤ rows, columns ≤ 200",),
        examples=(Example([["..#", "#..", "#.."]]), Example([[".#", "#."]])),
        hidden=([["."]], [["#"]], [["...", "##.", "..."]], [["." * 200] * 200]),
        reference=_shortest_grid_path,
    ),
    Problem(
        id="can-finish", title="Can Every Course Be Finished?", difficulty=A, tags=("graphs",),
        function="can_finish", params=("n", "prerequisites"),
        statement=(
            "There are `n` courses numbered 0 to n-1. Each `[course, before]` in `prerequisites` means `before` "
            "must be finished first. Return true if every course can be finished."
        ),
        constraints=("1 ≤ n ≤ 5,000", "0 ≤ len(prerequisites) ≤ 10,000"),
        examples=(Example([2, [[1, 0]]]), Example([2, [[1, 0], [0, 1]]], "Each course needs the other first.")),
        hidden=([1, []], [3, [[1, 0], [2, 1]]], [3, [[0, 0]]], [4, [[1, 0], [2, 1], [3, 2], [1, 3]]],
                [5000, [[i + 1, i] for i in range(4999)]]),
        reference=_can_finish,
    ),
    Problem(
        id="trapped-water", title="Trapped Rainwater", difficulty=A, tags=("two pointers", "arrays"),
        function="trapped_water", params=("heights",),
        statement=(
            "`heights` gives the height of bars of width 1. After rain, how many units of water are trapped "
            "between the bars?"
        ),
        constraints=("0 ≤ len(heights) ≤ 20,000", "0 ≤ heights[i] ≤ 100,000"),
        examples=(Example([[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]]),),
        hidden=([[]], [[5]], [[4, 2, 0, 3, 2, 5]], [[3, 0, 3]], [[abs(v) for v in _WAVE]]),
        reference=_trapped_water,
    ),
    Problem(
        id="smallest-window", title="Smallest Window Containing All Letters", difficulty=A,
        tags=("sliding window", "hashing", "strings"),
        function="smallest_window", params=("s", "t"),
        statement=(
            "Return the shortest stretch of `s` that contains every character of `t`, counting repeats. If several "
            "are equally short, return the leftmost. Return an empty string if there is none."
        ),
        constraints=("1 ≤ len(s), len(t) ≤ 20,000",),
        examples=(Example(["ADOBECODEBANC", "ABC"]), Example(["a", "aa"])),
        hidden=(["a", "a"], ["ab", "b"], ["aa", "aa"], ["bba", "ab"], ["x" * 10_000 + "yz", "zy"]),
        reference=_smallest_window,
    ),
    Problem(
        id="split-into-words", title="Split Into Dictionary Words", difficulty=A, tags=("dynamic programming", "strings"),
        function="can_split", params=("s", "words"),
        statement=(
            "Return true if `s` can be split into a sequence of one or more words from `words` (each word can be "
            "used any number of times)."
        ),
        constraints=("1 ≤ len(s) ≤ 300", "1 ≤ len(words) ≤ 1,000"),
        examples=(Example(["applepenapple", ["apple", "pen"]]), Example(["catsandog", ["cats", "dog", "sand", "and", "cat"]])),
        hidden=(["a", ["a"]], ["ab", ["a"]], ["aaaaaaa", ["aaa", "aaaa"]], ["a" * 150 + "b", ["a", "aa", "aaa"]]),
        reference=_can_split_into_words,
    ),
    Problem(
        id="signal-time", title="Time for a Signal to Reach Everyone", difficulty=A, tags=("graphs", "heap"),
        function="signal_time", params=("n", "edges", "source"),
        statement=(
            "Nodes are numbered 1 to `n`. Each `[u, v, w]` in `edges` is a one-way link from u to v taking w "
            "milliseconds. A signal starts at `source`. Return how long until every node has it, or -1 if some "
            "node never gets it."
        ),
        constraints=("1 ≤ n ≤ 1,000", "0 ≤ len(edges) ≤ 6,000", "0 ≤ w ≤ 100"),
        examples=(Example([4, [[2, 1, 1], [2, 3, 1], [3, 4, 1]], 2]), Example([2, [[1, 2, 1]], 2])),
        hidden=([1, [], 1], [2, [[1, 2, 5], [1, 2, 3]], 1], [3, [[1, 2, 1], [2, 3, 1], [1, 3, 5]], 1],
                [1000, [[i, i + 1, 1] for i in range(1, 1000)], 1]),
        reference=_signal_time,
    ),
    Problem(
        id="longest-mirror", title="Longest Palindromic Stretch", difficulty=A, tags=("strings", "dynamic programming"),
        function="longest_mirror", params=("s",),
        statement=(
            "Return the longest stretch of consecutive characters of `s` that reads the same backwards. If several "
            "are equally long, return the leftmost."
        ),
        constraints=("1 ≤ len(s) ≤ 1,000",),
        examples=(Example(["babad"], "'bab' and 'aba' are equally long; 'bab' comes first."), Example(["cbbd"])),
        hidden=(["a"], ["ac"], ["forgeeksskeegfor"], ["abacdfgdcaba"], ["ab" * 500]),
        reference=_longest_mirror,
    ),
    Problem(
        id="window-maximums", title="Maximum of Every Window", difficulty=A, tags=("sliding window", "stack"),
        function="window_maximums", params=("nums", "k"),
        statement="Return the largest value in each window of `k` consecutive values of `nums`, from left to right.",
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000",),
        examples=(Example([[1, 3, -1, -3, 5, 3, 6, 7], 3]),),
        hidden=([[1], 1], [[4, 2], 2], [[9, 8, 7, 6], 2], [[1, 1, 1], 3], [_WAVE, 1000]),
        reference=_window_maximums,
    ),
    Problem(
        id="subarrays-summing-to", title="Count Runs With a Given Sum", difficulty=A, tags=("hashing", "arrays"),
        function="count_runs_with_sum", params=("nums", "k"),
        statement="Return how many runs of consecutive values in `nums` (of any non-zero length) add up to `k`.",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(Example([[1, 1, 1], 2]), Example([[1, 2, 3], 3])),
        hidden=([[0], 0], [[0, 0, 0], 0], [[1, -1, 1, -1], 0], [[3, 4, 7, 2, -3, 1, 4, 2], 7], [_WAVE, 0]),
        reference=_subarrays_summing_to,
    ),
    Problem(
        id="largest-rectangle", title="Largest Rectangle in a Bar Chart", difficulty=A, tags=("stack", "arrays"),
        function="largest_rectangle", params=("heights",),
        statement="`heights` gives bars of width 1. Return the area of the largest rectangle that fits under the bars.",
        constraints=("1 ≤ len(heights) ≤ 20,000",),
        examples=(Example([[2, 1, 5, 6, 2, 3]], "The bars of height 5 and 6 give 5 × 2 = 10."),),
        hidden=([[0]], [[4]], [[2, 4]], [[3, 3, 3]], [list(range(1, 20_001))]),
        reference=_largest_rectangle,
    ),
)

BY_ID: dict[str, Problem] = {problem.id: problem for problem in PROBLEMS}
LEVELS = [B, I, A]


def _terms(text: str) -> set[str]:
    return {word.rstrip("s") for word in re.findall(r"[a-z]+", text.lower()) if len(word) > 2}


def pick(
    topic_text: str, difficulty: Difficulty, used: set[str], seed: str
) -> Problem:
    """A problem for this interview: unused, at `difficulty` (or the nearest level with one left),
    preferring tags that match the topic. Deterministic for the same interview and history."""
    wanted = _terms(topic_text)
    by_distance = sorted(LEVELS, key=lambda level: abs(LEVELS.index(level) - LEVELS.index(difficulty)))
    for level in by_distance:
        choices = [p for p in PROBLEMS if p.difficulty is level and p.id not in used]
        if choices:
            def rank(problem: Problem) -> tuple[int, int]:
                overlap = len(wanted & _terms(" ".join(problem.tags) + " " + problem.title))
                return (-overlap, hash_key(seed, problem.id))
            return min(choices, key=rank)
    return PROBLEMS[hash_key(seed, "any") % len(PROBLEMS)]  # Every problem used: start again.


def hash_key(*parts: str) -> int:
    """A stable hash (Python's own hash() changes between runs)."""
    value = 2166136261
    for byte in "|".join(parts).encode():
        value = ((value ^ byte) * 16777619) & 0xFFFFFFFF
    return value
