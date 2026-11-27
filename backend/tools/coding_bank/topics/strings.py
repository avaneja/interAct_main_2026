"""Strings (more of them; the first ones are in core.py)."""

import fnmatch
import re
from functools import lru_cache
from itertools import groupby

from tools.coding_bank.kit import word
from tools.coding_bank.spec import Spec, ex

T = "strings"
VOWELS = set("aeiouAEIOU")


def reverse_vowels(s):
    chars, i, j = list(s), 0, len(s) - 1
    while i < j:
        if chars[i] not in VOWELS:
            i += 1
        elif chars[j] not in VOWELS:
            j -= 1
        else:
            chars[i], chars[j] = chars[j], chars[i]
            i, j = i + 1, j - 1
    return "".join(chars)


def slow_vowels(s):
    found = [c for c in s if c in VOWELS]
    return "".join(found.pop() if c in VOWELS else c for c in s)


def run_length(s):
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        out.append(f"{s[i]}{j - i}")
        i = j
    return "".join(out)


def to_integer(s):
    i, n, sign, value = 0, len(s), 1, 0
    while i < n and s[i] == " ":
        i += 1
    if i < n and s[i] in "+-":
        sign, i = (-1 if s[i] == "-" else 1), i + 1
    while i < n and s[i].isdigit():
        value = value * 10 + int(s[i])
        i += 1
    return max(-(2**31), min(2**31 - 1, sign * value))


def slow_integer(s):
    match = re.match(r" *([+-]?\d+)", s)
    if not match:
        return 0
    return max(-(2**31), min(2**31 - 1, int(match.group(1))))


def zigzag(s, rows):
    if rows == 1:
        return s
    lines, row, step = [""] * rows, 0, 1
    for c in s:
        lines[row] += c
        if row == 0:
            step = 1
        elif row == rows - 1:
            step = -1
        row += step
    return "".join(lines)


def slow_zigzag(s, rows):
    if rows == 1:
        return s
    cycle = 2 * rows - 2
    placed = sorted(range(len(s)), key=lambda i: (min(i % cycle, cycle - i % cycle), i))
    return "".join(s[i] for i in placed)


def count_and_say(n):
    term = "1"
    for _ in range(n - 1):
        term = "".join(f"{len(list(run))}{digit}" for digit, run in groupby(term))
    return term


def slow_count_and_say(n):
    term = "1"
    for _ in range(n - 1):
        out, i = "", 0
        while i < len(term):
            j = i
            while j < len(term) and term[j] == term[i]:
                j += 1
            out += str(j - i) + term[i]
            i = j
        term = out
    return term


def decode(s):
    stack, count, current = [], 0, ""
    for c in s:
        if c.isdigit():
            count = count * 10 + int(c)
        elif c == "[":
            stack.append((current, count))
            current, count = "", 0
        elif c == "]":
            before, times = stack.pop()
            current = before + current * times
        else:
            current += c
    return current


def slow_decode(s):
    inner = re.compile(r"(\d+)\[([a-z]*)\]")
    while "[" in s:
        s = inner.sub(lambda m: m.group(2) * int(m.group(1)), s)
    return s


def _encoded(rng, depth=0):
    parts = []
    for _ in range(rng.randint(1, 3)):
        if depth < 2 and rng.random() < 0.4:
            parts.append(f"{rng.randint(1, 3)}[{_encoded(rng, depth + 1)}]")
        else:
            parts.append(word(rng, 2, "ab", n_min=1))
    return "".join(parts)


def multiply(a, b):
    if a == "0" or b == "0":
        return "0"
    digits = [0] * (len(a) + len(b))
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            total = int(a[i]) * int(b[j]) + digits[i + j + 1]
            digits[i + j + 1] = total % 10
            digits[i + j] += total // 10
    return "".join(map(str, digits)).lstrip("0")


def _number(rng):
    return str(rng.randint(0, 9)) if rng.random() < 0.2 else str(rng.randint(1, 9)) + word(rng, 5, "0123456789")


def shortest_palindrome(s):
    combined = s + "#" + s[::-1]
    fail = [0] * len(combined)
    for i in range(1, len(combined)):
        k = fail[i - 1]
        while k and combined[i] != combined[k]:
            k = fail[k - 1]
        fail[i] = k + (combined[i] == combined[k])
    return s[fail[-1]:][::-1] + s


def slow_shortest_palindrome(s):
    for cut in range(len(s), -1, -1):
        if s[:cut] == s[:cut][::-1]:
            return s[cut:][::-1] + s
    return s


def longest_happy_prefix(s):
    fail = [0] * len(s)
    for i in range(1, len(s)):
        k = fail[i - 1]
        while k and s[i] != s[k]:
            k = fail[k - 1]
        fail[i] = k + (s[i] == s[k])
    return s[: fail[-1]] if s else ""


def slow_happy(s):
    return next((s[:n] for n in range(len(s) - 1, 0, -1) if s[:n] == s[-n:]), "")


def regex_match(s, p):
    @lru_cache(maxsize=None)
    def match(i, j):
        if j == len(p):
            return i == len(s)
        first = i < len(s) and p[j] in (s[i], ".")
        if j + 1 < len(p) and p[j + 1] == "*":
            return match(i, j + 2) or (first and match(i + 1, j))
        return first and match(i + 1, j + 1)

    return match(0, 0)


def wildcard_match(s, p):
    match = [[False] * (len(p) + 1) for _ in range(len(s) + 1)]
    match[0][0] = True
    for j in range(1, len(p) + 1):
        match[0][j] = match[0][j - 1] and p[j - 1] == "*"
    for i in range(1, len(s) + 1):
        for j in range(1, len(p) + 1):
            if p[j - 1] == "*":
                match[i][j] = match[i][j - 1] or match[i - 1][j]
            else:
                match[i][j] = match[i - 1][j - 1] and p[j - 1] in (s[i - 1], "?")
    return match[-1][-1]


def _regex_pattern(rng):
    out = ""
    for _ in range(rng.randint(1, 4)):
        out += rng.choice("ab.")
        if rng.random() < 0.4:
            out += "*"
    return out


_TEXT = "".join("abcdefghij"[(i * i) % 10] for i in range(20000))

SPECS = [
    Spec(
        id="reverse-vowels", title="Reverse Only the Vowels", difficulty="beginner", topic="strings",
        tags=(T, "two pointers"), function="reverse_vowels", params=("s",),
        statement="Reverse the order of the vowels in `s` (a, e, i, o, u, in either case), leaving every other character in place.",
        constraints=("1 ≤ len(s) ≤ 100,000",),
        examples=(ex(["hello"], "holle"), ex(["IceCreAm"], "AceCreIm")),
        tests=(["a"], ["xyz"], ["aA"], [_TEXT]),
        solve=reverse_vowels, brute=slow_vowels, gen=lambda r: [word(r, 9, "abeiOu", n_min=1)],
    ),
    Spec(
        id="run-length-encoding", title="Run-Length Encoding", difficulty="beginner", topic="strings",
        tags=(T,), function="run_length", params=("s",),
        statement="Replace each run of the same letter by the letter followed by the run's length: \"aaabbc\" becomes \"a3b2c1\".",
        constraints=("1 ≤ len(s) ≤ 100,000", "s has lowercase letters only"),
        examples=(ex(["aaabbc"], "a3b2c1"), ex(["abc"], "a1b1c1")),
        tests=(["a"], ["aaaaaaaaaaaa"], ["abba"], [_TEXT]),
        solve=run_length, brute=lambda s: "".join(f"{k}{len(list(g))}" for k, g in groupby(s)),
        gen=lambda r: [word(r, 10, "ab", n_min=1)],
    ),
    Spec(
        id="string-to-integer", title="Read an Integer From Text", difficulty="intermediate", topic="strings",
        tags=(T, "parsing"), function="to_integer", params=("s",),
        statement=(
            "Read an integer the way C's atoi does: skip leading spaces, read an optional + or -, then read digits "
            "until the first non-digit. Return 0 if there are no digits. Clamp the result to the 32-bit range "
            "[-2^31, 2^31 - 1]."
        ),
        constraints=("0 ≤ len(s) ≤ 200",),
        examples=(ex(["42"], 42), ex(["   -042"], -42), ex(["1337c0d3"], 1337), ex(["words and 987"], 0)),
        tests=([""], ["+-12"], ["-91283472332"], ["   +0000000000012345678"]),
        solve=to_integer, brute=slow_integer, gen=lambda r: [word(r, 4, " ") + word(r, 1, "+-") + word(r, 6, "0123456789a ")],
    ),
    Spec(
        id="zigzag-conversion", title="Write a String in a Zigzag", difficulty="intermediate", topic="strings",
        tags=(T, "simulation"), function="zigzag", params=("s", "rows"),
        statement=(
            "Write `s` in a zigzag over `rows` rows (down the rows, then diagonally back up, and so on) and return "
            "the rows read one after another."
        ),
        constraints=("1 ≤ len(s) ≤ 1,000", "1 ≤ rows ≤ 1,000"),
        examples=(ex(["PAYPALISHIRING", 3], "PAHNAPLSIIGYIR"), ex(["PAYPALISHIRING", 4], "PINALSIGYAHRPI"), ex(["A", 1], "A")),
        tests=(["AB", 1], ["AB", 3], ["ABCDE", 2], [_TEXT[:1000], 17]),
        solve=zigzag, brute=slow_zigzag, gen=lambda r: [word(r, 12, "abcdef", n_min=1), r.randint(1, 5)],
    ),
    Spec(
        id="count-and-say", title="Count and Say", difficulty="intermediate", topic="strings",
        tags=(T, "simulation"), function="count_and_say", params=("n",),
        statement=(
            "The sequence starts with \"1\". Each next term reads the previous one aloud: \"1\" is one 1, so \"11\"; "
            "then two 1s, \"21\"; then one 2 one 1, \"1211\". Return the n-th term."
        ),
        constraints=("1 ≤ n ≤ 30",),
        examples=(ex([4], "1211"), ex([1], "1")),
        tests=([2], [5], [10], [30]),
        solve=count_and_say, brute=slow_count_and_say, gen=lambda r: [r.randint(1, 12)],
    ),
    Spec(
        id="decode-nested-string", title="Decode a Nested String", difficulty="intermediate", topic="strings",
        tags=(T, "stack", "recursion"), function="decode", params=("s",),
        statement="Expand `k[text]` into `text` repeated k times, working from the inside out: \"3[a2[c]]\" becomes \"accaccacc\".",
        constraints=("1 ≤ len(s) ≤ 30", "1 ≤ k ≤ 300", "the input is well formed and expands to at most 100,000 characters"),
        examples=(ex(["3[a]2[bc]"], "aaabcbc"), ex(["3[a2[c]]"], "accaccacc"), ex(["2[abc]3[cd]ef"], "abcabccdcdcdef")),
        tests=(["a"], ["1[b]"], ["10[a]"], ["100[ab10[c]]"]),
        solve=decode, brute=slow_decode, gen=lambda r: [_encoded(r)],
    ),
    Spec(
        id="multiply-strings", title="Multiply Two Big Numbers", difficulty="intermediate", topic="strings",
        tags=(T, "math"), function="multiply", params=("a", "b"),
        statement=(
            "`a` and `b` are non-negative integers written as strings. Return their product as a string, without "
            "converting the inputs to numbers directly (do it digit by digit)."
        ),
        constraints=("1 ≤ len(a), len(b) ≤ 200", "no leading zeros except \"0\""),
        examples=(ex(["2", "3"], "6"), ex(["123", "456"], "56088")),
        tests=(["0", "52"], ["9", "9"], ["999", "999"], ["9" * 200, "8" * 200]),
        solve=multiply, brute=lambda a, b: str(int(a) * int(b)), gen=lambda r: [_number(r), _number(r)],
    ),
    Spec(
        id="shortest-palindrome", title="Shortest Palindrome by Adding in Front", difficulty="advanced",
        topic="strings", tags=(T, "kmp", "string matching"), function="shortest_palindrome", params=("s",),
        statement="Add as few characters as possible to the front of `s` to make it a palindrome, and return the result. Aim for O(n).",
        constraints=("0 ≤ len(s) ≤ 50,000",),
        examples=(ex(["aacecaaa"], "aaacecaaa"), ex(["abcd"], "dcbabcd")),
        tests=([""], ["a"], ["aba"], ["a" * 25000 + "b" + "a" * 24999]),
        solve=shortest_palindrome, brute=slow_shortest_palindrome, gen=lambda r: [word(r, 9, "ab")],
    ),
    Spec(
        id="longest-happy-prefix", title="Longest Prefix That Is Also a Suffix", difficulty="advanced",
        topic="strings", tags=(T, "kmp", "string matching"), function="longest_happy_prefix", params=("s",),
        statement="Return the longest non-empty prefix of `s` that is also a suffix (but not the whole string), or \"\" if none. Aim for O(n).",
        constraints=("1 ≤ len(s) ≤ 100,000",),
        examples=(ex(["level"], "l"), ex(["ababab"], "abab")),
        tests=(["a"], ["aa"], ["abc"], ["ab" * 40000 + "a"]),
        solve=longest_happy_prefix, brute=slow_happy, brute_tests=False, gen=lambda r: [word(r, 10, "ab", n_min=1)],
    ),
    Spec(
        id="regex-matching", title="Match a Pattern With . and *", difficulty="advanced", topic="strings",
        tags=(T, "dynamic programming", "recursion"), function="regex_match", params=("s", "p"),
        statement=(
            "Return true if the pattern `p` matches all of `s`. In the pattern, `.` matches any single character and "
            "`*` matches zero or more of the character just before it."
        ),
        constraints=("1 ≤ len(s) ≤ 20", "1 ≤ len(p) ≤ 20", "every * follows a letter or ."),
        examples=(ex(["aa", "a"], False), ex(["aa", "a*"], True), ex(["ab", ".*"], True), ex(["aab", "c*a*b"], True)),
        tests=(["a", "."], ["ab", ".*c"], ["mississippi", "mis*is*p*."], ["aaaaaaaaaaaaaaaaaaab", "a*a*a*a*a*a*a*a*a*c"]),
        solve=regex_match, brute=lambda s, p: re.fullmatch(p, s) is not None, brute_tests=False,
        gen=lambda r: [word(r, 5, "ab", n_min=1), _regex_pattern(r)],
    ),
    Spec(
        id="wildcard-matching", title="Match a Pattern With ? and *", difficulty="advanced", topic="strings",
        tags=(T, "dynamic programming", "greedy"), function="wildcard_match", params=("s", "p"),
        statement=(
            "Return true if the pattern `p` matches all of `s`. `?` matches any single character and `*` matches "
            "any sequence of characters, including none."
        ),
        constraints=("0 ≤ len(s), len(p) ≤ 2,000",),
        examples=(ex(["aa", "a"], False), ex(["aa", "*"], True), ex(["cb", "?a"], False), ex(["adceb", "*a*b"], True)),
        tests=(["", "*"], ["", "?"], ["acdcb", "a*c?b"], ["a" * 1000 + "b", "*a*a*a*a*a*a*a*c"]),
        solve=wildcard_match, brute=fnmatch.fnmatchcase, brute_tests=False,
        gen=lambda r: [word(r, 6, "ab"), word(r, 5, "ab?*")],
    ),
]
