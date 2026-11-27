"""Stacks and monotonic stacks (more of them; the first ones are in core.py)."""

import itertools
import re

from tools.coding_bank.kit import ints, word
from tools.coding_bank.spec import Spec, ex

T = "stack"


class MinStack:
    def __init__(self):
        self.items = []  # (value, smallest so far)

    def push(self, val):
        self.items.append((val, min(val, self.items[-1][1]) if self.items else val))

    def pop(self):
        self.items.pop()

    def top(self):
        return self.items[-1][0]

    def get_min(self):
        return self.items[-1][1]


class SlowMinStack:
    def __init__(self):
        self.items = []

    def push(self, val):
        self.items.append(val)

    def pop(self):
        self.items.pop()

    def top(self):
        return self.items[-1]

    def get_min(self):
        return min(self.items)


def _min_stack_case(rng):
    ops, args, size = ["MinStack"], [[]], 0
    for _ in range(rng.randint(1, 16)):
        op = rng.choice(["push", "push", "pop", "top", "get_min"]) if size else "push"
        ops.append(op)
        args.append([rng.randint(-9, 9)] if op == "push" else [])
        size += 1 if op == "push" else -1 if op == "pop" else 0
    return [ops, args]


def _typed(s):
    out = []
    for c in s:
        if c == "#":
            if out:
                out.pop()
        else:
            out.append(c)
    return out


def backspace_compare(s, t):
    return _typed(s) == _typed(t)


def slow_backspace(s, t):
    def clean(x):
        while "#" in x:
            i = x.index("#")
            x = x[: max(0, i - 1)] + x[i + 1:]
        return x

    return clean(s) == clean(t)


def remove_adjacent_pairs(s):
    stack = []
    for c in s:
        if stack and stack[-1] == c:
            stack.pop()
        else:
            stack.append(c)
    return "".join(stack)


def slow_pairs(s):
    pattern = re.compile(r"(.)\1")
    while pattern.search(s):
        s = pattern.sub("", s, count=1)
    return s


def baseball(operations):
    scores = []
    for op in operations:
        if op == "+":
            scores.append(scores[-1] + scores[-2])
        elif op == "D":
            scores.append(2 * scores[-1])
        elif op == "C":
            scores.pop()
        else:
            scores.append(int(op))
    return sum(scores)


def _baseball(rng):
    ops, size = [], 0
    for _ in range(rng.randint(1, 10)):
        choices = [str(rng.randint(-9, 9))] + (["D", "C"] if size >= 1 else []) + (["+"] if size >= 2 else [])
        op = rng.choice(choices)
        ops.append(op)
        size += -1 if op == "C" else 1
    return [ops]


def eval_rpn(tokens):
    stack = []
    for t in tokens:
        if t in ("+", "-", "*", "/"):
            b, a = stack.pop(), stack.pop()
            stack.append(a + b if t == "+" else a - b if t == "-" else a * b if t == "*" else int(a / b))
        else:
            stack.append(int(t))
    return stack[0]


def slow_rpn(tokens):
    """Rebuild the expression tree and evaluate it recursively."""
    tokens = list(tokens)

    def take():
        t = tokens.pop()
        if t not in ("+", "-", "*", "/"):
            return int(t)
        b, a = take(), take()
        if t == "/":
            q = abs(a) // abs(b)
            return q if (a >= 0) == (b > 0) else -q
        return {"+": a + b, "-": a - b, "*": a * b}[t]

    return take()


def _rpn(rng):
    def build(depth):
        if depth == 0 or rng.random() < 0.3:
            return [str(rng.randint(-9, 9))]
        op = rng.choice("+-*/")
        left, right = build(depth - 1), build(depth - 1)
        if op == "/" and eval_rpn(right) == 0:
            right = ["1"]
        return left + right + [op]

    return [build(3)]


def next_greater_circular(nums):
    n, out, stack = len(nums), [-1] * len(nums), []
    for i in range(2 * n):
        while stack and nums[stack[-1]] < nums[i % n]:
            out[stack.pop()] = nums[i % n]
        if i < n:
            stack.append(i)
    return out


def slow_circular(nums):
    n = len(nums)
    return [next((nums[(i + k) % n] for k in range(1, n) if nums[(i + k) % n] > nums[i]), -1) for i in range(n)]


def asteroid_collision(asteroids):
    stack = []
    for a in asteroids:
        alive = True
        while alive and a < 0 and stack and stack[-1] > 0:
            if stack[-1] < -a:
                stack.pop()
            elif stack[-1] == -a:
                stack.pop()
                alive = False
            else:
                alive = False
        if alive:
            stack.append(a)
    return stack


def slow_asteroids(asteroids):
    row = list(asteroids)
    while True:
        for i in range(len(row) - 1):
            if row[i] > 0 > row[i + 1]:
                a, b = row[i], -row[i + 1]
                row[i:i + 2] = [] if a == b else [row[i]] if a > b else [row[i + 1]]
                break
        else:
            return row


def simplify_path(path):
    stack = []
    for part in path.split("/"):
        if part == "..":
            if stack:
                stack.pop()
        elif part and part != ".":
            stack.append(part)
    return "/" + "/".join(stack)


def slow_path(path):
    import posixpath

    cleaned = posixpath.normpath("/" + path.lstrip("/"))
    return "/" + cleaned.lstrip("/")


def _path(rng):
    parts = [rng.choice(["a", "b", "..", ".", "", "c.d", "..."]) for _ in range(rng.randint(1, 7))]
    return ["/" + "/".join(parts)]


def calculate_ii(s):
    stack, number, op = [], 0, "+"
    for i, c in enumerate(s):
        if c.isdigit():
            number = number * 10 + int(c)
        if (not c.isdigit() and c != " ") or i == len(s) - 1:
            if op == "+":
                stack.append(number)
            elif op == "-":
                stack.append(-number)
            elif op == "*":
                stack.append(stack.pop() * number)
            else:
                top = stack.pop()
                stack.append(int(top / number))
            op, number = c, 0
    return sum(stack)


def slow_calculate_ii(s):
    tokens = re.findall(r"\d+|[+\-*/]", s)
    # First pass: * and /, left to right (division truncates towards zero).
    values, ops = [int(tokens[0])], []
    for op, num in zip(tokens[1::2], tokens[2::2]):
        n = int(num)
        if op == "*":
            values[-1] *= n
        elif op == "/":
            values[-1] = int(values[-1] / n)
        else:
            values.append(n)
            ops.append(op)
    total = values[0]
    for op, v in zip(ops, values[1:]):
        total = total + v if op == "+" else total - v
    return total


def _calc_ii(rng):
    parts = [str(rng.randint(0, 20))]
    for _ in range(rng.randint(0, 5)):
        op = rng.choice("+-*/")
        parts += [op, str(rng.randint(1, 20) if op == "/" else rng.randint(0, 20))]
    return [rng.choice(["", " "]).join(parts)]


def longest_valid_parentheses(s):
    stack, best = [-1], 0
    for i, c in enumerate(s):
        if c == "(":
            stack.append(i)
        else:
            stack.pop()
            if stack:
                best = max(best, i - stack[-1])
            else:
                stack.append(i)
    return best


def slow_valid(s):
    def ok(x):
        depth = 0
        for c in x:
            depth += 1 if c == "(" else -1
            if depth < 0:
                return False
        return depth == 0

    return max((j - i for i in range(len(s)) for j in range(i + 2, len(s) + 1, 2) if ok(s[i:j])), default=0)


def smallest_distinct_subsequence(s):
    last = {c: i for i, c in enumerate(s)}
    stack, used = [], set()
    for i, c in enumerate(s):
        if c in used:
            continue
        while stack and c < stack[-1] and last[stack[-1]] > i:
            used.discard(stack.pop())
        stack.append(c)
        used.add(c)
    return "".join(stack)


def slow_distinct_subsequence(s):
    letters = len(set(s))
    return min(
        "".join(s[i] for i in idx)
        for idx in itertools.combinations(range(len(s)), letters)
        if len({s[i] for i in idx}) == letters
    )


def sum_of_minimums(arr):
    mod, n = 10**9 + 7, len(arr)
    left, right, stack = [0] * n, [0] * n, []
    for i in range(n):
        while stack and arr[stack[-1]] > arr[i]:
            stack.pop()
        left[i] = i - (stack[-1] if stack else -1)
        stack.append(i)
    stack = []
    for i in range(n - 1, -1, -1):
        while stack and arr[stack[-1]] >= arr[i]:
            stack.pop()
        right[i] = (stack[-1] if stack else n) - i
        stack.append(i)
    return sum(arr[i] * left[i] * right[i] for i in range(n)) % mod


_WAVE = [(i * 7919) % 10007 for i in range(10000)]

SPECS = [
    Spec(
        id="min-stack", title="A Stack That Knows Its Minimum", difficulty="beginner", topic="stack",
        tags=(T, "design"), kind="design", function="MinStack", params=(),
        methods=(("push", ("val",)), ("pop", ()), ("top", ()), ("get_min", ())),
        statement="Design a stack with `push(val)`, `pop()`, `top()` (the top value) and `get_min()` (the smallest value in the stack), each in O(1).",
        constraints=("pop, top and get_min are only called on a non-empty stack", "up to 30,000 calls"),
        examples=(ex([["MinStack", "push", "push", "push", "get_min", "pop", "top", "get_min"], [[], [-2], [0], [-3], [], [], [], []]],
                     [None, None, None, None, -3, None, 0, -2]),),
        tests=(
            [["MinStack", "push", "get_min"], [[], [5], []]],
            [["MinStack", "push", "push", "pop", "get_min"], [[], [1], [-1], [], []]],
            [["MinStack", "push", "push", "get_min", "top"], [[], [2], [2], [], []]],
            [["MinStack"] + ["push", "get_min"] * 5000 + ["pop", "get_min"] * 4999, [[]] + [a for v in _WAVE[:5000] for a in ([v], [])] + [[]] * 9998],
        ),
        solve=MinStack, brute=SlowMinStack, gen=_min_stack_case,
    ),
    Spec(
        id="backspace-compare", title="Same Text After Backspaces?", difficulty="beginner", topic="stack",
        tags=(T, "two pointers", "strings"), function="backspace_compare", params=("s", "t"),
        statement="In `s` and `t`, '#' is a backspace (deleting the character before it, if any). Return true if both type out the same text.",
        constraints=("1 ≤ len(s), len(t) ≤ 100,000",),
        examples=(ex(["ab#c", "ad#c"], True), ex(["ab##", "c#d#"], True), ex(["a#c", "b"], False)),
        tests=(["#", "a#"], ["a", "a#"], ["xy#z", "xzz#"], ["ab#" * 20000, "a" * 20000]),
        solve=backspace_compare, brute=slow_backspace, brute_tests=False,
        gen=lambda r: [word(r, 7, "ab#", n_min=1), word(r, 7, "ab#", n_min=1)],
    ),
    Spec(
        id="remove-adjacent-pairs", title="Remove Adjacent Equal Letters", difficulty="beginner", topic="stack",
        tags=(T, "strings"), function="remove_adjacent_pairs", params=("s",),
        statement="Repeatedly remove two equal letters next to each other until none are left, and return the result.",
        constraints=("1 ≤ len(s) ≤ 100,000",),
        examples=(ex(["abbaca"], "ca"), ex(["azxxzy"], "ay")),
        tests=(["a"], ["aa"], ["abba"], ["ab" * 20000 + "ba" * 20000 + "c"]),
        solve=remove_adjacent_pairs, brute=slow_pairs, brute_tests=False, gen=lambda r: [word(r, 10, "ab", n_min=1)],
    ),
    Spec(
        id="baseball-scores", title="Keep Score in an Odd Game", difficulty="beginner", topic="stack",
        tags=(T, "simulation"), function="baseball", params=("operations",),
        statement=(
            "Read the operations in order: an integer adds that score; \"+\" adds the sum of the last two scores; \"D\" "
            "adds double the last score; \"C\" removes the last score. Return the sum of the scores left. Every "
            "operation is valid."
        ),
        constraints=("1 ≤ len(operations) ≤ 1,000",),
        examples=(ex([["5", "2", "C", "D", "+"]], 30), ex([["5", "-2", "4", "C", "D", "9", "+", "+"]], 27), ex([["1", "C"]], 0)),
        tests=([["7"]], [["1", "D"]], [["1", "2", "+", "C"]], [["1", "1"] + ["+"] * 50]),
        solve=baseball,
        brute=lambda ops: sum(
            (lambda out: [out.append(out[-1] + out[-2]) if o == "+" else out.append(2 * out[-1]) if o == "D"
                          else out.pop() if o == "C" else out.append(int(o)) for o in ops] and out)([])
        ),
        gen=_baseball,
    ),
    Spec(
        id="evaluate-rpn", title="Evaluate Reverse Polish Notation", difficulty="intermediate", topic="stack",
        tags=(T, "math"), function="eval_rpn", params=("tokens",),
        statement=(
            "Evaluate an expression in reverse Polish notation (operators after their operands): [\"2\", \"1\", \"+\", "
            "\"3\", \"*\"] is (2 + 1) × 3. Division truncates towards zero. The expression is valid and never divides by zero."
        ),
        constraints=("1 ≤ len(tokens) ≤ 10,000", "every value fits in 32 bits"),
        examples=(ex([["2", "1", "+", "3", "*"]], 9), ex([["4", "13", "5", "/", "+"]], 6), ex([["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]], 22)),
        tests=([["7"]], [["7", "-2", "/"]], [["3", "4", "-"]], [["1"] + ["1", "+"] * 4999]),
        solve=eval_rpn, brute=slow_rpn, brute_tests=False, gen=_rpn,
    ),
    Spec(
        id="next-greater-circular", title="Next Bigger Value, Wrapping Round", difficulty="intermediate", topic="stack",
        tags=(T, "monotonic stack"), function="next_greater_circular", params=("nums",),
        statement="`nums` is circular (after the last value comes the first). For each value, return the next bigger value going forwards, or -1.",
        constraints=("1 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[1, 2, 1]], [2, -1, 2]), ex([[1, 2, 3, 4, 3]], [2, 3, 4, -1, 4])),
        tests=([[5]], [[2, 2]], [[3, 1, 2]], [_WAVE]),
        solve=next_greater_circular, brute=slow_circular, gen=lambda r: [ints(r, 9, 0, 5, n_min=1)],
    ),
    Spec(
        id="asteroid-collision", title="Asteroid Collisions", difficulty="intermediate", topic="stack",
        tags=(T, "simulation"), function="asteroid_collision", params=("asteroids",),
        statement=(
            "Each value is an asteroid: its size is the absolute value, and a positive one moves right, a negative one "
            "left, all at the same speed. When two meet, the smaller one explodes (both if equal). Return what is left."
        ),
        constraints=("2 ≤ len(asteroids) ≤ 10,000", "asteroids[i] ≠ 0"),
        examples=(ex([[5, 10, -5]], [5, 10]), ex([[8, -8]], []), ex([[10, 2, -5]], [10]), ex([[-2, -1, 1, 2]], [-2, -1, 1, 2])),
        tests=([[1, -1]], [[-1, 1]], [[1, 2, -3]], [[(i * 37) % 50 + 1 if i % 3 else -((i * 37) % 50 + 1) for i in range(10000)]]),
        solve=asteroid_collision, brute=slow_asteroids, brute_tests=False,
        gen=lambda r: [[r.choice([-1, 1]) * r.randint(1, 5) for _ in range(r.randint(2, 8))]],
    ),
    Spec(
        id="simplify-path", title="Simplify a File Path", difficulty="intermediate", topic="stack",
        tags=(T, "strings"), function="simplify_path", params=("path",),
        statement=(
            "Simplify an absolute Unix path: \".\" is the current folder, \"..\" goes up one (never above the root), "
            "repeated slashes count as one, and any other name (even \"...\") is a folder. Return the canonical path, "
            "with no trailing slash."
        ),
        constraints=("1 ≤ len(path) ≤ 3,000", "path starts with '/'"),
        examples=(ex(["/home/"], "/home"), ex(["/home//foo/"], "/home/foo"), ex(["/home/user/Documents/../Pictures"], "/home/user/Pictures"), ex(["/../"], "/")),
        tests=(["/"], ["/./."], ["/.../a/../b"], ["/" + "/".join(["x", "..", "y", "."] * 500)]),
        solve=simplify_path, brute=slow_path, gen=_path,
    ),
    Spec(
        id="basic-calculator-ii", title="Evaluate + - * / Without Brackets", difficulty="advanced", topic="stack",
        tags=(T, "math", "parsing"), function="calculate_ii", params=("s",),
        statement=(
            "Evaluate `s`, made of non-negative integers, +, -, *, / and spaces, with normal precedence (* and / first, "
            "left to right). Division truncates towards zero. Do not use eval."
        ),
        constraints=("1 ≤ len(s) ≤ 300,000", "the expression is valid and never divides by zero"),
        examples=(ex(["3+2*2"], 7), ex([" 3/2 "], 1), ex([" 3+5 / 2 "], 5)),
        tests=(["42"], ["1-1*1"], ["14-3/2"], ["+".join(f"{i}*2/3" for i in range(20000))]),
        solve=calculate_ii, brute=slow_calculate_ii, gen=_calc_ii,
    ),
    Spec(
        id="longest-valid-parentheses", title="Longest Balanced Bracket Run", difficulty="advanced", topic="stack",
        tags=(T, "dynamic programming", "strings"), function="longest_valid_parentheses", params=("s",),
        statement="`s` holds only '(' and ')'. Return the length of the longest run of consecutive characters that is balanced.",
        constraints=("0 ≤ len(s) ≤ 100,000",),
        examples=(ex(["(()"], 2), ex([")()())"], 4), ex([""], 0)),
        tests=(["("], ["()"], ["()(()"], ["(()" * 10000 + "()" * 20000]),
        solve=longest_valid_parentheses, brute=slow_valid, brute_tests=False, gen=lambda r: [word(r, 12, "()")],
    ),
    Spec(
        id="smallest-distinct-subsequence", title="Smallest Subsequence Using Each Letter Once", difficulty="advanced",
        topic="stack", tags=(T, "greedy", "monotonic stack"), function="smallest_distinct_subsequence", params=("s",),
        statement="Return the alphabetically smallest subsequence of `s` that contains every distinct letter of `s` exactly once.",
        constraints=("1 ≤ len(s) ≤ 10,000", "lowercase letters"),
        examples=(ex(["bcabc"], "abc"), ex(["cbacdcbc"], "acdb")),
        tests=(["a"], ["aa"], ["ecbacba"], ["".join(chr(97 + (i * i) % 26) for i in range(10000))]),
        solve=smallest_distinct_subsequence, brute=slow_distinct_subsequence, brute_tests=False,
        gen=lambda r: [word(r, 8, "abcd", n_min=1)],
    ),
    Spec(
        id="sum-of-run-minimums", title="Sum of the Minimum of Every Run", difficulty="advanced", topic="stack",
        tags=(T, "monotonic stack", "dynamic programming"), function="sum_of_minimums", params=("arr",),
        statement="Return the sum of min(run) over every run of consecutive values in `arr`, modulo 1,000,000,007. Aim for O(n).",
        constraints=("1 ≤ len(arr) ≤ 30,000", "1 ≤ arr[i] ≤ 30,000"),
        examples=(ex([[3, 1, 2, 4]], 17), ex([[11, 81, 94, 43, 3]], 444)),
        tests=([[5]], [[2, 2]], [[1, 2, 3]], [[v % 30000 + 1 for v in _WAVE * 3]]),
        solve=sum_of_minimums,
        brute=lambda a: sum(min(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1)) % (10**9 + 7),
        gen=lambda r: [ints(r, 9, 1, 9, n_min=1)],
    ),
]
