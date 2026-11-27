"""Recursion and backtracking. Slow solutions enumerate everything (bitmasks, itertools)."""

import itertools
from collections import Counter

from tools.coding_bank.kit import grid, ints, word
from tools.coding_bank.spec import Spec, ex

T = "backtracking"
PHONE = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}


def _masks(items):
    return [[x for i, x in enumerate(items) if mask >> i & 1] for mask in range(1 << len(items))]


# Beginner


def subsets(nums):
    out = [[]]
    for n in nums:
        out += [s + [n] for s in out]
    return out


def permutations(nums):
    out, used, path = [], [False] * len(nums), []

    def go():
        if len(path) == len(nums):
            out.append(path[:])
            return
        for i, n in enumerate(nums):
            if not used[i]:
                used[i] = True
                path.append(n)
                go()
                path.pop()
                used[i] = False

    go()
    return out


def letter_combinations(digits):
    if not digits:
        return []
    out = [""]
    for d in digits:
        out = [prefix + c for prefix in out for c in PHONE[d]]
    return out


def generate_parentheses(n):
    out = []

    def go(s, opened, closed):
        if len(s) == 2 * n:
            out.append(s)
            return
        if opened < n:
            go(s + "(", opened + 1, closed)
        if closed < opened:
            go(s + ")", opened, closed + 1)

    go("", 0, 0)
    return out


def _balanced(s):
    depth = 0
    for c in s:
        depth += 1 if c == "(" else -1
        if depth < 0:
            return False
    return depth == 0


def no_adjacent_ones(n):
    out = []

    def go(s):
        if len(s) == n:
            out.append(s)
            return
        go(s + "0")
        if not s.endswith("1"):
            go(s + "1")

    go("")
    return out


# Intermediate


def combination_sum(candidates, target):
    out, path = [], []
    options = sorted(candidates)

    def go(start, left):
        if left == 0:
            out.append(path[:])
            return
        for i in range(start, len(options)):
            if options[i] > left:
                break
            path.append(options[i])
            go(i, left - options[i])
            path.pop()

    go(0, target)
    return out


def slow_combination_sum(candidates, target):
    found = set()
    for size in range(1, target // min(candidates) + 1):
        for combo in itertools.combinations_with_replacement(sorted(candidates), size):
            if sum(combo) == target:
                found.add(combo)
    return [list(c) for c in found]


def combinations(n, k):
    out, path = [], []

    def go(start):
        if len(path) == k:
            out.append(path[:])
            return
        for i in range(start, n + 1):
            path.append(i)
            go(i + 1)
            path.pop()

    go(1)
    return out


def subsets_with_dup(nums):
    nums = sorted(nums)
    out, path = [], []

    def go(start):
        out.append(path[:])
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue
            path.append(nums[i])
            go(i + 1)
            path.pop()

    go(0)
    return out


def word_exists(board, target):
    rows, cols = len(board), len(board[0])
    cells = [list(r) for r in board]

    def go(r, c, i):
        if i == len(target):
            return True
        if not (0 <= r < rows and 0 <= c < cols) or cells[r][c] != target[i]:
            return False
        cells[r][c] = "#"
        found = any(go(r + dr, c + dc, i + 1) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        cells[r][c] = target[i]
        return found

    return any(go(r, c, 0) for r in range(rows) for c in range(cols))


def slow_word_exists(board, target):
    """Breadth-first over (cell, letters matched, cells used)."""
    rows, cols = len(board), len(board[0])
    states = [((r, c), frozenset([(r, c)])) for r in range(rows) for c in range(cols) if board[r][c] == target[0]]
    for i in range(1, len(target)):
        states = [
            ((nr, nc), used | {(nr, nc)})
            for (r, c), used in states
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in used and board[nr][nc] == target[i]
        ]
    return bool(states)


def palindrome_partitions(s):
    out, path = [], []

    def go(start):
        if start == len(s):
            out.append(path[:])
            return
        for end in range(start + 1, len(s) + 1):
            piece = s[start:end]
            if piece == piece[::-1]:
                path.append(piece)
                go(end)
                path.pop()

    go(0)
    return out


def slow_partitions(s):
    out = []
    for cuts in itertools.product((False, True), repeat=max(len(s) - 1, 0)):
        pieces, start = [], 0
        for i, cut in enumerate(cuts, 1):
            if cut:
                pieces.append(s[start:i])
                start = i
        pieces.append(s[start:])
        if all(p == p[::-1] for p in pieces):
            out.append(pieces)
    return out


# Advanced


def count_queens(n):
    cols, diag, anti = set(), set(), set()

    def go(r):
        if r == n:
            return 1
        total = 0
        for c in range(n):
            if c in cols or r - c in diag or r + c in anti:
                continue
            cols.add(c), diag.add(r - c), anti.add(r + c)
            total += go(r + 1)
            cols.discard(c), diag.discard(r - c), anti.discard(r + c)
        return total

    return go(0)


def slow_queens(n):
    return sum(
        all(abs(p[i] - p[j]) != j - i for i in range(n) for j in range(i + 1, n))
        for p in itertools.permutations(range(n))
    )


def combination_sum_once(candidates, target):
    nums = sorted(candidates)
    out, path = [], []

    def go(start, left):
        if left == 0:
            out.append(path[:])
            return
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue
            if nums[i] > left:
                break
            path.append(nums[i])
            go(i + 1, left - nums[i])
            path.pop()

    go(0, target)
    return out


def find_words(board, words):
    trie = {}
    for w in words:
        node = trie
        for c in w:
            node = node.setdefault(c, {})
        node["$"] = w
    rows, cols = len(board), len(board[0])
    cells = [list(r) for r in board]
    found = set()

    def go(r, c, node):
        letter = cells[r][c]
        if letter not in node:
            return
        nxt = node[letter]
        if "$" in nxt:
            found.add(nxt["$"])
        cells[r][c] = "#"
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols:
                go(nr, nc, nxt)
        cells[r][c] = letter

    for r in range(rows):
        for c in range(cols):
            go(r, c, trie)
    return sorted(found)


def add_operators(num, target):
    out = []

    def go(i, expr, value, last):
        if i == len(num):
            if value == target:
                out.append(expr)
            return
        for j in range(i + 1, len(num) + 1):
            piece = num[i:j]
            if len(piece) > 1 and piece[0] == "0":
                break
            n = int(piece)
            if i == 0:
                go(j, piece, n, n)
            else:
                go(j, f"{expr}+{piece}", value + n, n)
                go(j, f"{expr}-{piece}", value - n, -n)
                go(j, f"{expr}*{piece}", value - last + last * n, last * n)

    go(0, "", 0, 0)
    return out


def slow_add_operators(num, target):
    out = []
    for signs in itertools.product(("", "+", "-", "*"), repeat=len(num) - 1):
        expr = num[0] + "".join(s + d for s, d in zip(signs, num[1:]))
        numbers = expr.replace("+", " ").replace("-", " ").replace("*", " ").split()
        if any(len(x) > 1 and x[0] == "0" for x in numbers):
            continue
        if eval(expr) == target:  # noqa: S307 - digits and + - * only, built here.
            out.append(expr)
    return out


def can_split_equal(nums, k):
    total = sum(nums)
    if total % k:
        return False
    side = total // k
    nums = sorted(nums, reverse=True)
    if nums and nums[0] > side:
        return False
    buckets = [0] * k

    def go(i):
        if i == len(nums):
            return True
        seen = set()
        for b in range(k):
            if buckets[b] + nums[i] <= side and buckets[b] not in seen:
                seen.add(buckets[b])
                buckets[b] += nums[i]
                if go(i + 1):
                    return True
                buckets[b] -= nums[i]
        return False

    return go(0)


def slow_split(nums, k):
    total = sum(nums)
    if total % k:
        return False
    for labels in itertools.product(range(k), repeat=len(nums)):
        sums = [0] * k
        for n, label in zip(nums, labels):
            sums[label] += n
        if len(set(sums)) == 1:
            return True
    return False


_BOARD = ["ABCE", "SFCS", "ADEE"]
_WORDS_BOARD = ["oaan", "etae", "ihkr", "iflv"]

SPECS = [
    Spec(
        id="all-subsets", title="All Subsets", difficulty="beginner", topic="backtracking",
        tags=(T, "recursion", "bit manipulation"), function="subsets", params=("nums",), compare="any_order_nested",
        statement="`nums` has distinct integers. Return every subset (the power set), in any order.",
        constraints=("0 ≤ len(nums) ≤ 10", "values are distinct"),
        examples=(ex([[1, 2, 3]], [[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]), ex([[0]], [[], [0]])),
        tests=([[]], [[5, -5]], [[1, 2, 3, 4]], [list(range(10))]),
        solve=subsets, brute=_masks, gen=lambda r: [r.sample(range(-9, 10), r.randint(0, 6))],
    ),
    Spec(
        id="all-permutations", title="All Orderings", difficulty="beginner", topic="backtracking",
        tags=(T, "recursion"), function="permutations", params=("nums",), compare="any_order",
        statement="`nums` has distinct integers. Return every ordering (permutation) of them, in any order.",
        constraints=("1 ≤ len(nums) ≤ 7", "values are distinct"),
        examples=(ex([[1, 2, 3]], [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]), ex([[0, 1]], [[0, 1], [1, 0]])),
        tests=([[1]], [[-1, 1]], [[4, 5, 6, 7]], [list(range(7))]),
        solve=permutations, brute=lambda nums: [list(p) for p in itertools.permutations(nums)],
        gen=lambda r: [r.sample(range(-9, 10), r.randint(1, 5))],
    ),
    Spec(
        id="phone-letter-combinations", title="Letters From a Phone Keypad", difficulty="beginner", topic="backtracking",
        tags=(T, "strings"), function="letter_combinations", params=("digits",), compare="any_order",
        statement=(
            "On a phone keypad, 2 is abc, 3 def, 4 ghi, 5 jkl, 6 mno, 7 pqrs, 8 tuv and 9 wxyz. Return every "
            "string the digits could spell, in any order (an empty list for no digits)."
        ),
        constraints=("0 ≤ len(digits) ≤ 4", "digits are 2 to 9"),
        examples=(ex(["23"], ["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]), ex([""], [])),
        tests=(["2"], ["79"], ["234"], ["9999"]),
        solve=letter_combinations,
        brute=lambda digits: ["".join(p) for p in itertools.product(*(PHONE[d] for d in digits))] if digits else [],
        gen=lambda r: [word(r, 4, "23456789")],
    ),
    Spec(
        id="generate-parentheses", title="Every Balanced Bracket String", difficulty="beginner", topic="backtracking",
        tags=(T, "recursion", "strings"), function="generate_parentheses", params=("n",), compare="any_order",
        statement="Return every string of `n` pairs of round brackets that is balanced, in any order.",
        constraints=("1 ≤ n ≤ 8",),
        examples=(ex([3], ["((()))", "(()())", "(())()", "()(())", "()()()"]), ex([1], ["()"])),
        tests=([2], [4], [5], [8]),
        solve=generate_parentheses,
        brute=lambda n: ["".join(p) for p in itertools.product("()", repeat=2 * n) if _balanced("".join(p))],
        gen=lambda r: [r.randint(1, 6)],
    ),
    Spec(
        id="no-adjacent-ones", title="Binary Strings Without Two 1s in a Row", difficulty="beginner",
        topic="backtracking", tags=(T, "recursion", "strings"), function="no_adjacent_ones", params=("n",),
        compare="any_order",
        statement="Return every string of 0s and 1s of length `n` with no two 1s next to each other, in any order.",
        constraints=("1 ≤ n ≤ 16",),
        examples=(ex([3], ["000", "001", "010", "100", "101"]), ex([1], ["0", "1"])),
        tests=([2], [4], [10], [16]),
        solve=no_adjacent_ones,
        brute=lambda n: ["".join(p) for p in itertools.product("01", repeat=n) if "11" not in "".join(p)],
        gen=lambda r: [r.randint(1, 10)],
    ),
    Spec(
        id="combination-sum", title="Coins That Make a Total (Reuse Allowed)", difficulty="intermediate",
        topic="backtracking", tags=(T,), function="combination_sum", params=("candidates", "target"),
        compare="any_order_nested",
        statement=(
            "`candidates` are distinct positive integers, each usable any number of times. Return every "
            "combination (as a list, in any order) that adds up to `target`, without repeating a combination."
        ),
        constraints=("1 ≤ len(candidates) ≤ 30", "2 ≤ candidates[i] ≤ 40", "1 ≤ target ≤ 40"),
        examples=(ex([[2, 3, 6, 7], 7], [[2, 2, 3], [7]]), ex([[2], 1], [])),
        tests=([[2, 3, 5], 8], [[7, 3, 2], 18], [[5, 10], 3], [[2, 3, 4, 5, 6, 7, 8], 20]),
        solve=combination_sum, brute=slow_combination_sum,
        gen=lambda r: [r.sample(range(2, 12), r.randint(1, 4)), r.randint(1, 16)],
    ),
    Spec(
        id="choose-k-of-n", title="Choose K Numbers From 1 to N", difficulty="intermediate", topic="backtracking",
        tags=(T, "recursion"), function="combinations", params=("n", "k"), compare="any_order_nested",
        statement="Return every way to choose `k` different numbers from 1 to `n`, in any order.",
        constraints=("1 ≤ k ≤ n ≤ 16",),
        examples=(ex([4, 2], [[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]), ex([1, 1], [[1]])),
        tests=([3, 3], [5, 1], [6, 3], [16, 4]),
        solve=combinations, brute=lambda n, k: [list(c) for c in itertools.combinations(range(1, n + 1), k)],
        gen=lambda r: (lambda n: [n, r.randint(1, n)])(r.randint(1, 8)),
    ),
    Spec(
        id="subsets-with-repeats", title="Subsets When Values Repeat", difficulty="intermediate", topic="backtracking",
        tags=(T, "sorting"), function="subsets_with_dup", params=("nums",), compare="any_order_nested",
        statement="`nums` may contain repeated values. Return every distinct subset, in any order, with no subset twice.",
        constraints=("0 ≤ len(nums) ≤ 10",),
        examples=(ex([[1, 2, 2]], [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]), ex([[0]], [[], [0]])),
        tests=([[]], [[3, 3, 3]], [[4, 4, 1, 4]], [[1, 2, 2, 3, 3, 3, 4, 5, 5, 6]]),
        solve=subsets_with_dup, brute=lambda nums: [list(s) for s in {tuple(sorted(m)) for m in _masks(nums)}],
        gen=lambda r: [ints(r, 7, 0, 3)],
    ),
    Spec(
        id="word-search", title="Find a Word in a Letter Grid", difficulty="intermediate", topic="backtracking",
        tags=(T, "matrix", "dfs"), function="word_exists", params=("board", "word"),
        statement=(
            "`board` is a grid of letters (a list of equal-length strings). Return true if `word` can be traced "
            "through neighbouring cells (up, down, left, right), using each cell at most once."
        ),
        constraints=("1 ≤ rows, columns ≤ 6", "1 ≤ len(word) ≤ 15"),
        examples=(ex([_BOARD, "ABCCED"], True), ex([_BOARD, "SEE"], True), ex([_BOARD, "ABCB"], False, "B would be used twice.")),
        tests=([["a"], "a"], [["ab"], "ba"], [["aa"], "aaa"], [["aaaaaa"] * 6, "a" * 14 + "b"]),
        solve=word_exists, brute=slow_word_exists, brute_tests=False,
        gen=lambda r: [grid(r, 3, 3, "ab"), word(r, 5, "ab", n_min=1)],
    ),
    Spec(
        id="palindrome-partitions", title="Split a String Into Palindromes", difficulty="intermediate",
        topic="backtracking", tags=(T, "strings", "dynamic programming"), function="palindrome_partitions",
        params=("s",), compare="any_order",
        statement="Return every way to split `s` into pieces that are each palindromes (pieces in order), in any order.",
        constraints=("1 ≤ len(s) ≤ 12",),
        examples=(ex(["aab"], [["a", "a", "b"], ["aa", "b"]]), ex(["a"], [["a"]])),
        tests=(["ab"], ["aaa"], ["racecar"], ["aaaaaaaaaaab"]),
        solve=palindrome_partitions, brute=slow_partitions, gen=lambda r: [word(r, 7, "ab", n_min=1)],
    ),
    Spec(
        id="n-queens-count", title="Count N-Queens Placements", difficulty="advanced", topic="backtracking",
        tags=(T, "recursion"), function="count_queens", params=("n",),
        statement="Return how many ways there are to place `n` queens on an n × n chessboard so that no two attack each other.",
        constraints=("1 ≤ n ≤ 10",),
        examples=(ex([4], 2), ex([1], 1)),
        tests=([2], [3], [6], [10]),
        solve=count_queens, brute=slow_queens, brute_tests=False, gen=lambda r: [r.randint(1, 7)],
    ),
    Spec(
        id="combination-sum-once", title="Combinations Using Each Item Once", difficulty="advanced", topic="backtracking",
        tags=(T, "sorting"), function="combination_sum_once", params=("candidates", "target"),
        compare="any_order_nested",
        statement=(
            "`candidates` are positive integers and may repeat. Using each item at most once, return every "
            "distinct combination that adds up to `target`, in any order, with no combination twice."
        ),
        constraints=("1 ≤ len(candidates) ≤ 100", "1 ≤ candidates[i] ≤ 50", "1 ≤ target ≤ 30"),
        examples=(ex([[10, 1, 2, 7, 6, 1, 5], 8], [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]), ex([[2, 5, 2, 1, 2], 5], [[1, 2, 2], [5]])),
        tests=([[1], 2], [[1, 1, 1], 2], [[3, 1, 3, 5, 1, 1], 8], [[1] * 50 + [2] * 50, 30]),
        solve=combination_sum_once, brute_tests=False,
        brute=lambda c, t: [list(s) for s in {tuple(sorted(m)) for m in _masks(c) if sum(m) == t}],
        gen=lambda r: [ints(r, 9, 1, 6, n_min=1), r.randint(1, 12)],
    ),
    Spec(
        id="word-search-many", title="Find Many Words in a Letter Grid", difficulty="advanced", topic="backtracking",
        tags=(T, "trie", "matrix"), function="find_words", params=("board", "words"), compare="any_order",
        statement=(
            "Return every word from `words` that can be traced through neighbouring cells of `board` (up, down, "
            "left, right), using each cell at most once per word. Each word appears once in the answer."
        ),
        constraints=("1 ≤ rows, columns ≤ 12", "1 ≤ len(words) ≤ 3,000", "1 ≤ len(words[i]) ≤ 10"),
        examples=(ex([_WORDS_BOARD, ["oath", "pea", "eat", "rain"]], ["eat", "oath"]), ex([["ab", "cd"], ["abcb"]], [])),
        tests=([["a"], ["a", "b"]], [["ab"], ["ab", "ba", "aba"]], [_WORDS_BOARD, ["oa", "oaa", "eta", "hike", "flv"]],
               [["abcdefghijkl"] * 12, ["".join("abcdefghijkl"[(i + j) % 12] for j in range(1 + i % 10)) for i in range(2000)]]),
        solve=find_words, brute=lambda board, words: sorted({w for w in words if slow_word_exists(board, w)}),
        gen=lambda r: [grid(r, 3, 3, "ab"), [word(r, 4, "ab", n_min=1) for _ in range(r.randint(1, 6))]],
    ),
    Spec(
        id="add-operators", title="Insert Operators to Reach a Target", difficulty="advanced", topic="backtracking",
        tags=(T, "math", "strings"), function="add_operators", params=("num", "target"), compare="any_order",
        statement=(
            "`num` is a string of digits. Insert +, - or * between some digits (or none) so the expression equals "
            "`target`, using normal precedence (* before + and -). Return every such expression, in any order. "
            "Numbers may not have leading zeros (0 alone is fine)."
        ),
        constraints=("1 ≤ len(num) ≤ 9", "-2^31 ≤ target ≤ 2^31 - 1"),
        examples=(ex(["123", 6], ["1*2*3", "1+2+3"]), ex(["232", 8], ["2*3+2", "2+3*2"]), ex(["105", 5], ["1*0+5", "10-5"])),
        tests=(["3456237490", 9191], ["00", 0], ["5", 5], ["123456789", 45]),
        solve=add_operators, brute=slow_add_operators, gen=lambda r: [word(r, 5, "0123456789", n_min=1), r.randint(-20, 40)],
    ),
    Spec(
        id="k-equal-sum-groups", title="Split Into K Groups With Equal Sums", difficulty="advanced", topic="backtracking",
        tags=(T, "dynamic programming", "bit manipulation"), function="can_split_equal", params=("nums", "k"),
        statement="Return true if `nums` can be split into `k` non-empty groups that all have the same sum.",
        constraints=("1 ≤ k ≤ len(nums) ≤ 16", "1 ≤ nums[i] ≤ 10,000"),
        examples=(ex([[4, 3, 2, 3, 5, 2, 1], 4], True, "(5), (1, 4), (2, 3), (2, 3)."), ex([[1, 2, 3, 4], 3], False)),
        tests=([[5], 1], [[1, 1], 2], [[2, 2, 2, 2, 3, 3], 3], [[10] * 8 + [5] * 8, 4]),
        solve=can_split_equal, brute=slow_split, brute_tests=False, gen=lambda r: (lambda v: [v, r.randint(1, min(4, len(v)))])(ints(r, 6, 1, 6, n_min=1)),
    ),
]
