"""Hashing (more of them; the first ones are in core.py)."""

import itertools
from collections import Counter, OrderedDict, defaultdict
from math import gcd

from tools.coding_bank.kit import ints, word, words
from tools.coding_bank.spec import Spec, ex

T = "hashing"


def contains_duplicate(nums):
    return len(set(nums)) != len(nums)


def intersection(a, b):
    return sorted(set(a) & set(b))


def ransom_note(note, magazine):
    have = Counter(magazine)
    return all(have[c] >= n for c, n in Counter(note).items())


def isomorphic(s, t):
    forward, backward = {}, {}
    for a, b in zip(s, t):
        if forward.setdefault(a, b) != b or backward.setdefault(b, a) != a:
            return False
    return True


def longest_consecutive(nums):
    values, best = set(nums), 0
    for n in values:
        if n - 1 not in values:
            length = 1
            while n + length in values:
                length += 1
            best = max(best, length)
    return best


def slow_consecutive(nums):
    values = sorted(set(nums))
    best = run = 0
    for i, v in enumerate(values):
        run = run + 1 if i and v == values[i - 1] + 1 else 1
        best = max(best, run)
    return best


def four_sum_count(a, b, c, d):
    sums = Counter(x + y for x in a for y in b)
    return sum(sums[-(x + y)] for x in c for y in d)


def brick_wall(wall):
    edges = Counter()
    for row in wall:
        position = 0
        for brick in row[:-1]:
            position += brick
            edges[position] += 1
    return len(wall) - max(edges.values(), default=0)


def slow_wall(wall):
    width = sum(wall[0])
    best = len(wall)
    for x in range(1, width):
        crossed = 0
        for row in wall:
            ends = set(itertools.accumulate(row))
            crossed += x not in ends
        best = min(best, crossed)
    return best


def _wall(rng):
    width = rng.randint(1, 6)
    rows = []
    for _ in range(rng.randint(1, 4)):
        row, left = [], width
        while left:
            brick = rng.randint(1, left)
            row.append(brick)
            left -= brick
        rows.append(row)
    return [rows]


class LFUCache:
    def __init__(self, capacity):
        self.capacity, self.values, self.counts = capacity, {}, {}
        self.groups = defaultdict(OrderedDict)  # count -> keys, least recently used first
        self.lowest = 0

    def _touch(self, key):
        count = self.counts[key]
        del self.groups[count][key]
        if not self.groups[count]:
            del self.groups[count]
            if self.lowest == count:
                self.lowest += 1
        self.counts[key] = count + 1
        self.groups[count + 1][key] = None

    def get(self, key):
        if key not in self.values:
            return -1
        self._touch(key)
        return self.values[key]

    def put(self, key, value):
        if self.capacity == 0:
            return
        if key in self.values:
            self.values[key] = value
            self._touch(key)
            return
        if len(self.values) >= self.capacity:
            old, _ = self.groups[self.lowest].popitem(last=False)
            if not self.groups[self.lowest]:
                del self.groups[self.lowest]
            del self.values[old], self.counts[old]
        self.values[key], self.counts[key], self.lowest = value, 1, 1
        self.groups[1][key] = None


class SlowLFU:
    def __init__(self, capacity):
        self.capacity, self.items, self.clock = capacity, {}, 0  # key -> [value, uses, last use]

    def get(self, key):
        if key not in self.items:
            return -1
        self.clock += 1
        self.items[key][1] += 1
        self.items[key][2] = self.clock
        return self.items[key][0]

    def put(self, key, value):
        if self.capacity == 0:
            return
        self.clock += 1
        if key in self.items:
            item = self.items[key]
            item[0], item[1], item[2] = value, item[1] + 1, self.clock
            return
        if len(self.items) >= self.capacity:
            victim = min(self.items, key=lambda k: (self.items[k][1], self.items[k][2]))
            del self.items[victim]
        self.items[key] = [value, 1, self.clock]


def _lfu_case(rng):
    ops, args = ["LFUCache"], [[rng.randint(0, 3)]]
    for _ in range(rng.randint(1, 25)):
        if rng.random() < 0.5:
            ops.append("get")
            args.append([rng.randint(1, 5)])
        else:
            ops.append("put")
            args.append([rng.randint(1, 5), rng.randint(0, 9)])
    return [ops, args]


def max_points_on_line(points):
    if len(points) <= 2:
        return len(points)
    best = 0
    for i, (x1, y1) in enumerate(points):
        slopes = Counter()
        for x2, y2 in points[i + 1:]:
            dx, dy = x2 - x1, y2 - y1
            g = gcd(dx, dy)
            dx, dy = dx // g, dy // g
            if dx < 0 or (dx == 0 and dy < 0):
                dx, dy = -dx, -dy
            slopes[(dx, dy)] += 1
        best = max(best, 1 + max(slopes.values(), default=0))
    return best


def slow_points(points):
    if len(points) <= 2:
        return len(points)
    best = 2
    for (x1, y1), (x2, y2) in itertools.combinations(points, 2):
        best = max(best, sum((x2 - x1) * (y - y1) == (y2 - y1) * (x - x1) for x, y in points))
    return best


def _distinct_points(rng):
    cells = rng.sample([(x, y) for x in range(-3, 4) for y in range(-3, 4)], rng.randint(1, 8))
    return [[list(c) for c in cells]]


def concatenation_starts(s, words_):
    size, count = len(words_[0]), len(words_)
    need, out = Counter(words_), []
    for offset in range(size):
        seen, start, used = Counter(), offset, 0
        for end in range(offset, len(s) - size + 1, size):
            piece = s[end:end + size]
            if piece not in need:
                seen, start, used = Counter(), end + size, 0
                continue
            seen[piece] += 1
            used += 1
            while seen[piece] > need[piece]:
                seen[s[start:start + size]] -= 1
                start, used = start + size, used - 1
            if used == count:
                out.append(start)
                seen[s[start:start + size]] -= 1
                start, used = start + size, used - 1
    return sorted(out)


def slow_concatenation(s, words_):
    size, total = len(words_[0]), len(words_) * len(words_[0])
    need = Counter(words_)
    return [i for i in range(len(s) - total + 1) if Counter(s[i + j:i + j + size] for j in range(0, total, size)) == need]


def longest_repeat(s):
    def repeats(length):
        if length == 0:
            return True
        base, mod = 131, (1 << 61) - 1
        power, value = pow(base, length, mod), 0
        seen = {}
        for i, c in enumerate(s):
            value = (value * base + ord(c)) % mod
            if i >= length:
                value = (value - ord(s[i - length]) * power) % mod
            if i >= length - 1:
                start = i - length + 1
                for other in seen.get(value, ()):
                    if s[other:other + length] == s[start:start + length]:
                        return True
                seen.setdefault(value, []).append(start)
        return False

    lo, hi = 0, len(s) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if repeats(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo


def slow_repeat(s):
    best = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            k = 0
            while j + k < len(s) and s[i + k] == s[j + k]:
                k += 1
            best = max(best, k)
    return best


_WAVE = [(i * 7919) % 10007 - 5000 for i in range(10000)]

SPECS = [
    Spec(
        id="contains-duplicate", title="Any Value Twice?", difficulty="beginner", topic="hashing",
        tags=(T, "arrays"), function="contains_duplicate", params=("nums",),
        statement="Return true if some value appears at least twice in `nums`.",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[1, 2, 3, 1]], True), ex([[1, 2, 3, 4]], False)),
        tests=([[1]], [[2, 2]], [[-1, 1]], [list(range(20000))]),
        solve=contains_duplicate, brute=lambda nums: any(a == b for a, b in itertools.combinations(nums, 2)),
        gen=lambda r: [ints(r, 8, 0, 9, n_min=1)],
    ),
    Spec(
        id="intersection-of-two-lists", title="Values in Both Lists", difficulty="beginner", topic="hashing",
        tags=(T, "arrays"), function="intersection", params=("a", "b"),
        statement="Return the values that appear in both `a` and `b`, each once, in increasing order.",
        constraints=("1 ≤ len(a), len(b) ≤ 10,000",),
        examples=(ex([[1, 2, 2, 1], [2, 2]], [2]), ex([[4, 9, 5], [9, 4, 9, 8, 4]], [4, 9])),
        tests=([[1], [2]], [[1, 1], [1]], [[3, 1, 2], [2, 3]], [_WAVE, _WAVE[::3]]),
        solve=intersection, brute=lambda a, b: sorted({x for x in a if x in b}),
        gen=lambda r: [ints(r, 8, 0, 9, n_min=1), ints(r, 8, 0, 9, n_min=1)],
    ),
    Spec(
        id="ransom-note", title="Cut Letters From a Magazine", difficulty="beginner", topic="hashing",
        tags=(T, "strings", "counting"), function="ransom_note", params=("note", "magazine"),
        statement="Return true if `note` can be spelled using letters from `magazine`, each letter of the magazine at most once.",
        constraints=("1 ≤ len(note), len(magazine) ≤ 100,000",),
        examples=(ex(["a", "b"], False), ex(["aa", "aab"], True)),
        tests=(["a", "a"], ["aa", "ab"], ["abc", "cba"], ["".join("abcdefghij"[(i * i) % 10] for i in range(30000)), "abcdefghij" * 4000]),
        solve=ransom_note, brute=lambda note, mag: all(note.count(c) <= mag.count(c) for c in set(note)),
        gen=lambda r: [word(r, 5, "abc", n_min=1), word(r, 7, "abc", n_min=1)],
    ),
    Spec(
        id="isomorphic-strings", title="Same Pattern of Letters", difficulty="beginner", topic="hashing",
        tags=(T, "strings"), function="isomorphic", params=("s", "t"),
        statement=(
            "`s` and `t` have the same length. Return true if the letters of `s` can be replaced to get `t`: each "
            "letter always maps to the same letter, and no two letters map to the same one."
        ),
        constraints=("1 ≤ len(s) = len(t) ≤ 50,000",),
        examples=(ex(["egg", "add"], True), ex(["foo", "bar"], False), ex(["badc", "baba"], False)),
        tests=(["a", "b"], ["ab", "aa"], ["paper", "title"], ["abcdefghij" * 5000, "bcdefghija" * 5000]),
        solve=isomorphic,
        brute=lambda s, t: [s.index(c) for c in s] == [t.index(c) for c in t],
        gen=lambda r: (lambda n: [word(r, n, "abc", n_min=n), word(r, n, "xyz", n_min=n)])(r.randint(1, 6)),
    ),
    Spec(
        id="longest-consecutive-run", title="Longest Run of Consecutive Numbers", difficulty="intermediate",
        topic="hashing", tags=(T, "arrays"), function="longest_consecutive", params=("nums",),
        statement="Return the length of the longest set of consecutive integers (like 4, 5, 6) found anywhere in `nums`, in O(n) time.",
        constraints=("0 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[100, 4, 200, 1, 3, 2]], 4), ex([[0, 3, 7, 2, 5, 8, 4, 6, 0, 1]], 9)),
        tests=([[]], [[5]], [[1, 2, 0, 1]], [_WAVE]),
        solve=longest_consecutive, brute=slow_consecutive, gen=lambda r: [ints(r, 9, 0, 12)],
    ),
    Spec(
        id="four-sum-count", title="Count Zero Sums Across Four Lists", difficulty="intermediate", topic="hashing",
        tags=(T, "arrays"), function="four_sum_count", params=("a", "b", "c", "d"),
        statement="The four lists have the same length n. Return how many tuples (i, j, k, l) have a[i] + b[j] + c[k] + d[l] = 0. Aim for O(n²).",
        constraints=("1 ≤ n ≤ 200",),
        examples=(ex([[1, 2], [-2, -1], [-1, 2], [0, 2]], 2), ex([[0], [0], [0], [0]], 1)),
        tests=([[1], [1], [1], [1]], [[1, -1], [1, -1], [1, -1], [1, -1]], [[0, 1], [0, 1], [0, -1], [-1, 0]],
               [[i % 7 - 3 for i in range(200)]] * 4),
        solve=four_sum_count,
        brute=lambda a, b, c, d: sum(w + x + y + z == 0 for w in a for x in b for y in c for z in d), brute_tests=False,
        gen=lambda r: (lambda n: [ints(r, n, -3, 3, n_min=n) for _ in range(4)])(r.randint(1, 4)),
    ),
    Spec(
        id="brick-wall", title="Cross the Fewest Bricks", difficulty="intermediate", topic="hashing",
        tags=(T, "prefix sums"), function="brick_wall", params=("wall",),
        statement=(
            "Each row of the wall lists its brick widths from left to right; every row has the same total width. "
            "Draw one vertical line (not at either edge). Return the fewest bricks it can cut through (a line along "
            "a gap between bricks does not cut them)."
        ),
        constraints=("1 ≤ rows ≤ 10,000", "total bricks ≤ 20,000"),
        examples=(ex([[[1, 2, 2, 1], [3, 1, 2], [1, 3, 2], [2, 4], [3, 1, 2], [1, 3, 1, 1]]], 2), ex([[[1], [1], [1]]], 3)),
        tests=([[[1, 1]]], [[[2], [1, 1]]], [[[1, 2], [2, 1], [1, 1, 1]]], [[[i % 3 + 1, 10 - i % 3 - 1] for i in range(10000)]]),
        solve=brick_wall, brute=slow_wall, gen=_wall,
    ),
    Spec(
        id="lfu-cache", title="Least Frequently Used Cache", difficulty="advanced", topic="hashing",
        tags=(T, "design", "linked list"), kind="design", function="LFUCache", params=("capacity",),
        methods=(("get", ("key",)), ("put", ("key", "value"))),
        statement=(
            "A cache holds at most `capacity` entries. `get(key)` returns the value or -1. `put(key, value)` adds or "
            "updates an entry. When a new key does not fit, drop the key used the fewest times (gets and puts both "
            "count); among those, the one used least recently. Both should run in O(1) on average."
        ),
        constraints=("0 ≤ capacity ≤ 10,000", "up to 20,000 calls"),
        examples=(
            ex([["LFUCache", "put", "put", "get", "put", "get", "get", "put", "get", "get", "get"],
                [[2], [1, 1], [2, 2], [1], [3, 3], [2], [3], [4, 4], [1], [3], [4]]],
               [None, None, None, 1, None, -1, 3, None, -1, 3, 4]),
        ),
        tests=(
            [["LFUCache", "put", "get"], [[0], [1, 1], [1]]],
            [["LFUCache", "put", "put", "get"], [[1], [1, 1], [2, 2], [1]]],
            [["LFUCache", "put", "get", "put", "get", "get"], [[1], [1, 1], [1], [2, 2], [1], [2]]],
            [["LFUCache"] + ["put", "get", "get"] * 3000, [[64]] + [a for i in range(3000) for a in ([i % 100, i], [i % 37], [(i * 7) % 100])]],
        ),
        solve=LFUCache, brute=SlowLFU, gen=_lfu_case,
    ),
    Spec(
        id="max-points-on-a-line", title="Most Points on One Straight Line", difficulty="advanced", topic="hashing",
        tags=(T, "math", "geometry"), function="max_points_on_line", params=("points",),
        statement="`points` are distinct. Return the most of them that lie on one straight line.",
        constraints=("1 ≤ len(points) ≤ 300", "-10^4 ≤ x, y ≤ 10^4"),
        examples=(ex([[[1, 1], [2, 2], [3, 3]]], 3), ex([[[1, 1], [3, 2], [5, 3], [4, 1], [2, 3], [1, 4]]], 4)),
        tests=([[[0, 0]]], [[[0, 0], [1, 1]]], [[[0, 0], [0, 1], [0, -5], [1, 0]]], [[[i, (i * i) % 17] for i in range(300)]]),
        solve=max_points_on_line, brute=slow_points, gen=_distinct_points,
    ),
    Spec(
        id="concatenated-word-windows", title="Where All the Words Appear Together", difficulty="advanced",
        topic="hashing", tags=(T, "sliding window", "strings"), function="concatenation_starts", params=("s", "words"),
        statement=(
            "All `words` have the same length. Return, in increasing order, every index of `s` where a substring "
            "starts that is all the words joined together in some order, each used exactly once."
        ),
        constraints=("1 ≤ len(s) ≤ 10,000", "1 ≤ len(words) ≤ 1,000", "1 ≤ len(words[i]) ≤ 30"),
        examples=(ex(["barfoothefoobarman", ["foo", "bar"]], [0, 9]), ex(["wordgoodgoodgoodbestword", ["word", "good", "best", "word"]], []),
                  ex(["barfoofoobarthefoobarman", ["bar", "foo", "the"]], [6, 9, 12])),
        tests=(["a", ["a"]], ["aaa", ["a", "a"]], ["abab", ["ab", "ba"]], ["ab" * 5000, ["ab", "ab", "ba"]]),
        solve=concatenation_starts, brute=slow_concatenation,
        gen=lambda r: (lambda size: [word(r, 12, "ab", n_min=1), [word(r, size, "ab", n_min=size) for _ in range(r.randint(1, 3))]])(r.randint(1, 2)),
    ),
    Spec(
        id="longest-repeated-substring", title="Longest Substring That Repeats", difficulty="advanced", topic="hashing",
        tags=(T, "rolling hash", "binary search"), function="longest_repeat", params=("s",),
        statement=(
            "Return the length of the longest substring that appears in `s` at least twice (the two appearances may "
            "overlap). Aim for about O(n log n), for example with rolling hashes and binary search."
        ),
        constraints=("1 ≤ len(s) ≤ 30,000",),
        examples=(ex(["banana"], 3, "\"ana\" appears twice."), ex(["abcd"], 0)),
        tests=(["a"], ["aa"], ["abab"], ["".join("abcdefghij"[(i * i) % 11 % 10] for i in range(30000))]),
        solve=longest_repeat, brute=slow_repeat, gen=lambda r: [word(r, 12, "ab", n_min=1)],
    ),
]
