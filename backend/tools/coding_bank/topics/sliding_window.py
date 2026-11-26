"""Sliding windows (more of them; the first ones are in core.py)."""

import itertools
from collections import Counter

from tools.coding_bank.kit import ints, word
from tools.coding_bank.spec import Spec, ex

T = "sliding window"
VOWELS = set("aeiou")


def _windows(nums):
    return [(i, j) for i in range(len(nums)) for j in range(i + 1, len(nums) + 1)]


def max_average(nums, k):
    total = best = sum(nums[:k])
    for i in range(k, len(nums)):
        total += nums[i] - nums[i - k]
        best = max(best, total)
    return best / k


def nearby_duplicate(nums, k):
    window = set()
    for i, n in enumerate(nums):
        if n in window:
            return True
        window.add(n)
        if len(window) > k:
            window.discard(nums[i - k])
    return False


def max_vowels(s, k):
    count = best = sum(c in VOWELS for c in s[:k])
    for i in range(k, len(s)):
        count += (s[i] in VOWELS) - (s[i - k] in VOWELS)
        best = max(best, count)
    return best


def good_triples(s):
    return sum(len(set(s[i:i + 3])) == 3 for i in range(len(s) - 2))


def slow_triples(s):
    return sum(a != b and b != c and a != c for a, b, c in zip(s, s[1:], s[2:]))


def min_score_spread(nums, k):
    nums = sorted(nums)
    return min(nums[i + k - 1] - nums[i] for i in range(len(nums) - k + 1))


def min_length_at_least(target, nums):
    start, total, best = 0, 0, len(nums) + 1
    for end, n in enumerate(nums):
        total += n
        while total >= target:
            best = min(best, end - start + 1)
            total -= nums[start]
            start += 1
    return best if best <= len(nums) else 0


def replace_to_repeat(s, k):
    counts, start, top, best = Counter(), 0, 0, 0
    for end, c in enumerate(s):
        counts[c] += 1
        top = max(top, counts[c])
        while end - start + 1 - top > k:
            counts[s[start]] -= 1
            start += 1
        best = max(best, end - start + 1)
    return best


def slow_replace(s, k):
    return max((j - i for i, j in _windows(s) if (j - i) - max(Counter(s[i:j]).values()) <= k), default=0)


def contains_permutation(s1, s2):
    need, window = Counter(s1), Counter(s2[: len(s1)])
    if window == need:
        return True
    for i in range(len(s1), len(s2)):
        window[s2[i]] += 1
        window[s2[i - len(s1)]] -= 1
        if window[s2[i - len(s1)]] == 0:
            del window[s2[i - len(s1)]]
        if window == need:
            return True
    return False


def ones_after_flips(nums, k):
    start, zeros, best = 0, 0, 0
    for end, n in enumerate(nums):
        zeros += n == 0
        while zeros > k:
            zeros -= nums[start] == 0
            start += 1
        best = max(best, end - start + 1)
    return best


def exactly_k_distinct(nums, k):
    def at_most(limit):
        counts, start, total = Counter(), 0, 0
        for end, n in enumerate(nums):
            counts[n] += 1
            while len(counts) > limit:
                counts[nums[start]] -= 1
                if counts[nums[start]] == 0:
                    del counts[nums[start]]
                start += 1
            total += end - start + 1
        return total

    return at_most(k) - at_most(k - 1)


def min_k_flips(nums, k):
    flipped, flips, ends = 0, 0, [0] * (len(nums) + 1)
    for i, n in enumerate(nums):
        flipped ^= ends[i]
        if n ^ flipped == 0:
            if i + k > len(nums):
                return -1
            flips += 1
            flipped ^= 1
            ends[i + k] ^= 1
    return flips


def slow_k_flips(nums, k):
    nums, flips = list(nums), 0
    for i in range(len(nums)):
        if nums[i] == 0:
            if i + k > len(nums):
                return -1
            for j in range(i, i + k):
                nums[j] ^= 1
            flips += 1
    return flips


def max_distinct_window(nums, k):
    counts, total, best = Counter(), 0, 0
    for i, n in enumerate(nums):
        counts[n] += 1
        total += n
        if i >= k:
            old = nums[i - k]
            counts[old] -= 1
            total -= old
            if counts[old] == 0:
                del counts[old]
        if i >= k - 1 and len(counts) == k:
            best = max(best, total)
    return best


_WAVE = [(i * 7919) % 10007 - 5000 for i in range(10000)]
_TEXT = "".join("abcdeiou"[(i * i) % 8] for i in range(20000))

SPECS = [
    Spec(
        id="max-average-window", title="Best Average Over K Days", difficulty="beginner", topic="sliding-window",
        tags=(T, "arrays"), function="max_average", params=("nums", "k"),
        statement="Return the largest average of `k` consecutive values in `nums`.",
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000",),
        examples=(ex([[1, 12, -5, -6, 50, 3], 4], 12.75), ex([[5], 1], 5.0)),
        tests=([[1, 2], 1], [[1, 2], 2], [[-1, -2, -3], 2], [_WAVE, 333]),
        solve=max_average, brute=lambda nums, k: max(sum(nums[i:i + k]) for i in range(len(nums) - k + 1)) / k,
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 9, n_min=1)),
    ),
    Spec(
        id="nearby-duplicate", title="A Repeat Within K Positions", difficulty="beginner", topic="sliding-window",
        tags=(T, "hashing"), function="nearby_duplicate", params=("nums", "k"),
        statement="Return true if two different positions i and j hold the same value and |i - j| ≤ k.",
        constraints=("1 ≤ len(nums) ≤ 20,000", "0 ≤ k ≤ 10^5"),
        examples=(ex([[1, 2, 3, 1], 3], True), ex([[1, 2, 3, 1, 2, 3], 2], False)),
        tests=([[1], 1], [[1, 1], 0], [[1, 0, 1, 1], 1], [list(range(10000)) * 2, 9999]),
        solve=nearby_duplicate,
        brute=lambda nums, k: any(nums[i] == nums[j] and j - i <= k for i, j in itertools.combinations(range(len(nums)), 2)),
        gen=lambda r: [ints(r, 9, 0, 4, n_min=1), r.randint(0, 4)],
    ),
    Spec(
        id="most-vowels-in-window", title="Most Vowels in a Window", difficulty="beginner", topic="sliding-window",
        tags=(T, "strings"), function="max_vowels", params=("s", "k"),
        statement="Return the most vowels (a, e, i, o, u) in any `k` consecutive characters of `s`.",
        constraints=("1 ≤ k ≤ len(s) ≤ 100,000",),
        examples=(ex(["abciiidef", 3], 3), ex(["leetcode", 3], 2), ex(["rhythms", 4], 0)),
        tests=(["a", 1], ["ab", 1], ["bab", 3], [_TEXT, 77]),
        solve=max_vowels, brute=lambda s, k: max(sum(c in VOWELS for c in s[i:i + k]) for i in range(len(s) - k + 1)),
        gen=lambda r: (lambda s: [s, r.randint(1, len(s))])(word(r, 9, "abe", n_min=1)),
    ),
    Spec(
        id="distinct-triples", title="Windows of Three Different Letters", difficulty="beginner", topic="sliding-window",
        tags=(T, "strings"), function="good_triples", params=("s",),
        statement="Return how many runs of 3 consecutive characters in `s` have three different characters.",
        constraints=("1 ≤ len(s) ≤ 100,000",),
        examples=(ex(["xyzzaz"], 1), ex(["aababcabc"], 4)),
        tests=(["a"], ["abc"], ["aaa"], [_TEXT]),
        solve=good_triples, brute=slow_triples, gen=lambda r: [word(r, 9, "abc", n_min=1)],
    ),
    Spec(
        id="min-score-spread", title="Closest Group of K Scores", difficulty="beginner", topic="sliding-window",
        tags=(T, "sorting"), function="min_score_spread", params=("nums", "k"),
        statement="Pick `k` scores from `nums`. Return the smallest possible difference between the highest and lowest picked.",
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000",),
        examples=(ex([[90], 1], 0), ex([[9, 4, 1, 7], 2], 2)),
        tests=([[1, 5], 2], [[3, 3, 3], 2], [[1, 10, 2, 9], 3], [_WAVE, 50]),
        solve=min_score_spread,
        brute=lambda nums, k: min(max(c) - min(c) for c in itertools.combinations(nums, k)), brute_tests=False,
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 7, 0, 20, n_min=1)),
    ),
    Spec(
        id="min-length-at-least", title="Shortest Run Reaching a Total", difficulty="intermediate",
        topic="sliding-window", tags=(T, "two pointers"), function="min_length_at_least", params=("target", "nums"),
        statement="`nums` holds positive integers. Return the length of the shortest run of consecutive values whose sum is at least `target`, or 0 if none.",
        constraints=("1 ≤ target ≤ 10^9", "1 ≤ len(nums) ≤ 20,000", "1 ≤ nums[i] ≤ 10^4"),
        examples=(ex([7, [2, 3, 1, 2, 4, 3]], 2, "[4, 3]."), ex([4, [1, 4, 4]], 1), ex([11, [1, 1, 1, 1, 1, 1, 1, 1]], 0)),
        tests=([1, [1]], [3, [1, 1]], [6, [1, 2, 3]], [5_000_000, [(i * 37) % 1000 + 1 for i in range(20000)]]),
        solve=min_length_at_least,
        brute=lambda t, nums: min((j - i for i, j in _windows(nums) if sum(nums[i:j]) >= t), default=0),
        gen=lambda r: [r.randint(1, 20), ints(r, 9, 1, 6, n_min=1)],
    ),
    Spec(
        id="replace-to-repeat", title="Longest Run After K Replacements", difficulty="intermediate",
        topic="sliding-window", tags=(T, "strings", "counting"), function="replace_to_repeat", params=("s", "k"),
        statement="You may change at most `k` characters of `s`. Return the length of the longest run of one repeated character you can make.",
        constraints=("1 ≤ len(s) ≤ 100,000", "0 ≤ k ≤ len(s)"),
        examples=(ex(["ABAB", 2], 4), ex(["AABABBA", 1], 4)),
        tests=(["A", 0], ["AB", 0], ["ABBB", 1], ["".join("ABC"[(i * i) % 3] for i in range(20000)), 500]),
        solve=replace_to_repeat, brute=slow_replace, gen=lambda r: [word(r, 9, "AB", n_min=1), r.randint(0, 3)],
    ),
    Spec(
        id="contains-permutation", title="Does a Shuffle of S1 Appear in S2?", difficulty="intermediate",
        topic="sliding-window", tags=(T, "hashing", "strings"), function="contains_permutation", params=("s1", "s2"),
        statement="Return true if some rearrangement of `s1` appears in `s2` as consecutive characters.",
        constraints=("1 ≤ len(s1), len(s2) ≤ 10,000",),
        examples=(ex(["ab", "eidbaooo"], True), ex(["ab", "eidboaoo"], False)),
        tests=(["a", "a"], ["ab", "a"], ["abc", "cbabca"], ["abcdefghij" * 50, "".join("abcdefghij"[(i * 3) % 10] for i in range(10000))]),
        solve=contains_permutation,
        brute=lambda a, b: any(sorted(b[i:i + len(a)]) == sorted(a) for i in range(len(b) - len(a) + 1)),
        gen=lambda r: [word(r, 3, "abc", n_min=1), word(r, 8, "abc", n_min=1)],
    ),
    Spec(
        id="ones-after-flips", title="Longest Run of 1s After K Flips", difficulty="intermediate",
        topic="sliding-window", tags=(T, "two pointers"), function="ones_after_flips", params=("nums", "k"),
        statement="`nums` holds 0s and 1s. You may flip at most `k` zeros to ones. Return the longest run of consecutive 1s you can get.",
        constraints=("1 ≤ len(nums) ≤ 100,000", "0 ≤ k ≤ len(nums)"),
        examples=(ex([[1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2], 6), ex([[0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3], 10)),
        tests=([[0], 0], [[0], 1], [[1, 0, 1], 0], [[(i * i) % 3 % 2 for i in range(30000)], 700]),
        solve=ones_after_flips, brute=lambda nums, k: max((j - i for i, j in _windows(nums) if nums[i:j].count(0) <= k), default=0),
        gen=lambda r: [ints(r, 10, 0, 1, n_min=1), r.randint(0, 3)],
    ),
    Spec(
        id="exactly-k-distinct", title="Runs With Exactly K Different Values", difficulty="advanced",
        topic="sliding-window", tags=(T, "hashing", "counting"), function="exactly_k_distinct", params=("nums", "k"),
        statement="Return how many runs of consecutive values in `nums` contain exactly `k` different values. Aim for O(n).",
        constraints=("1 ≤ len(nums) ≤ 20,000", "1 ≤ k ≤ len(nums)"),
        examples=(ex([[1, 2, 1, 2, 3], 2], 7), ex([[1, 2, 1, 3, 4], 3], 3)),
        tests=([[1], 1], [[1, 1], 2], [[1, 2, 2, 1], 1], [[(i * i) % 17 for i in range(20000)], 5]),
        solve=exactly_k_distinct, brute=lambda nums, k: sum(len(set(nums[i:j])) == k for i, j in _windows(nums)),
        gen=lambda r: [ints(r, 9, 0, 3, n_min=1), r.randint(1, 3)],
    ),
    Spec(
        id="min-k-bit-flips", title="Fewest Flips of K Bits in a Row", difficulty="advanced", topic="sliding-window",
        tags=(T, "greedy", "bit manipulation"), function="min_k_flips", params=("nums", "k"),
        statement=(
            "`nums` holds 0s and 1s. One move flips every bit in a run of `k` consecutive positions. Return the fewest "
            "moves that make every bit 1, or -1 if it cannot be done. Aim for O(n), not O(n · k)."
        ),
        constraints=("1 ≤ k ≤ len(nums) ≤ 100,000",),
        examples=(ex([[0, 1, 0], 1], 2), ex([[1, 1, 0], 2], -1), ex([[0, 0, 0, 1, 0, 1, 1, 0], 3], 3)),
        tests=([[1], 1], [[0], 1], [[0, 0], 2], [[(i // 7) % 2 for i in range(70000)], 7]),
        solve=min_k_flips, brute=slow_k_flips, brute_tests=False,
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 9, 0, 1, n_min=1)),
    ),
    Spec(
        id="max-distinct-window", title="Best Sum of K Different Values in a Row", difficulty="advanced",
        topic="sliding-window", tags=(T, "hashing"), function="max_distinct_window", params=("nums", "k"),
        statement="Over all runs of exactly `k` consecutive values that are all different, return the largest sum, or 0 if there is none.",
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000", "1 ≤ nums[i] ≤ 10^5"),
        examples=(ex([[1, 5, 4, 2, 9, 9, 9], 3], 15), ex([[4, 4, 4], 3], 0)),
        tests=([[1], 1], [[2, 2], 1], [[1, 2, 1, 3], 2], [[(i * i) % 97 + 1 for i in range(20000)], 12]),
        solve=max_distinct_window,
        brute=lambda nums, k: max([sum(nums[i:i + k]) for i in range(len(nums) - k + 1) if len(set(nums[i:i + k])) == k], default=0),
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 9, 1, 5, n_min=1)),
    ),
]
