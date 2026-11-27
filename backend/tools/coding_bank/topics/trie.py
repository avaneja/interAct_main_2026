"""Tries (prefix trees). Slow solutions use plain string methods, never a trie."""

import itertools
from collections import defaultdict

from tools.coding_bank.kit import ints, word, words
from tools.coding_bank.spec import Spec, ex

T = "trie"


class _Trie:
    def __init__(self):
        self.root = {}

    def add(self, w):
        node = self.root
        for c in w:
            node = node.setdefault(c, {})
            node["#"] = node.get("#", 0) + 1
        node["$"] = True
        return node

    def find(self, prefix):
        node = self.root
        for c in prefix:
            if c not in node:
                return None
            node = node[c]
        return node


# Beginner


def longest_common_prefix(strs):
    trie = _Trie()
    for s in strs:
        trie.add(s)
    prefix, node = [], trie.root
    while "$" not in node:  # Stop where some word ends.
        letters = [c for c in node if c not in ("#", "$")]
        if len(letters) != 1 or node[letters[0]]["#"] != len(strs):
            break
        prefix.append(letters[0])
        node = node[letters[0]]
    return "".join(prefix)


def slow_common_prefix(strs):
    best = ""
    for length in range(1, min(map(len, strs)) + 1):
        if all(s[:length] == strs[0][:length] for s in strs):
            best = strs[0][:length]
    return best


def count_with_prefix(words_, prefix):
    trie = _Trie()
    for w in words_:
        trie.add(w)
    node = trie.find(prefix)
    return 0 if node is None else node.get("#", len(words_)) if prefix else len(words_)


def prefix_hits(words_, queries):
    trie = _Trie()
    for w in words_:
        trie.add(w)
    return [trie.find(q) is not None for q in queries]


def longest_buildable_word(words_):
    trie = _Trie()
    for w in words_:
        trie.add(w)
    best = ""
    stack = [(trie.root, "")]
    while stack:
        node, prefix = stack.pop()
        if len(prefix) > len(best) or (len(prefix) == len(best) and prefix < best):
            best = prefix
        for c, child in node.items():
            if c not in "#$" and "$" in child:
                stack.append((child, prefix + c))
    return best


def slow_buildable(words_):
    known = set(words_)
    good = [w for w in known if all(w[:i] in known for i in range(1, len(w) + 1))]
    return min(good, key=lambda w: (-len(w), w), default="")


def prefix_counts(words_):
    trie = _Trie()
    for w in words_:
        trie.add(w)
    return [trie.find(w)["#"] for w in words_]


# Intermediate


class Trie:
    def __init__(self):
        self.root = {}

    def insert(self, word_):
        node = self.root
        for c in word_:
            node = node.setdefault(c, {})
        node["$"] = True

    def _walk(self, text):
        node = self.root
        for c in text:
            node = node.get(c)
            if node is None:
                return None
        return node

    def search(self, word_):
        node = self._walk(word_)
        return bool(node) and "$" in node

    def starts_with(self, prefix):
        return self._walk(prefix) is not None


class SlowTrie:
    def __init__(self):
        self.words = set()

    def insert(self, word_):
        self.words.add(word_)

    def search(self, word_):
        return word_ in self.words

    def starts_with(self, prefix):
        return any(w.startswith(prefix) for w in self.words)


def replace_with_roots(roots, sentence):
    trie = _Trie()
    for r in roots:
        trie.add(r)
    out = []
    for w in sentence.split():
        node, cut = trie.root, None
        for i, c in enumerate(w):
            node = node.get(c)
            if node is None:
                break
            if "$" in node:
                cut = i + 1
                break
        out.append(w[:cut] if cut else w)
    return " ".join(out)


def slow_roots(roots, sentence):
    return " ".join(
        min((r for r in roots if w.startswith(r)), key=len, default=w) for w in sentence.split()
    )


def search_suggestions(products, search_word):
    trie = {}
    for p in sorted(products):
        node = trie
        for c in p:
            node = node.setdefault(c, {"_": []})
            if len(node["_"]) < 3:
                node["_"].append(p)
    out, node = [], trie
    for c in search_word:
        node = node.get(c) if node else None
        out.append(list(node["_"]) if node else [])
    return out


def slow_suggestions(products, search_word):
    return [sorted(p for p in products if p.startswith(search_word[:i]))[:3] for i in range(1, len(search_word) + 1)]


class WordDictionary:
    def __init__(self):
        self.root = {}

    def add_word(self, word_):
        node = self.root
        for c in word_:
            node = node.setdefault(c, {})
        node["$"] = True

    def search(self, pattern):
        def go(node, i):
            if i == len(pattern):
                return "$" in node
            if pattern[i] == ".":
                return any(go(child, i + 1) for c, child in node.items() if c != "$")
            child = node.get(pattern[i])
            return child is not None and go(child, i + 1)

        return go(self.root, 0)


class SlowDictionary:
    def __init__(self):
        self.words = []

    def add_word(self, word_):
        self.words.append(word_)

    def search(self, pattern):
        return any(len(w) == len(pattern) and all(p in (".", c) for p, c in zip(pattern, w)) for w in self.words)


class MapSum:
    def __init__(self):
        self.root, self.values = {}, {}

    def insert(self, key, val):
        change = val - self.values.get(key, 0)
        self.values[key] = val
        node = self.root
        for c in key:
            node = node.setdefault(c, {"#": 0})
            node["#"] += change

    def sum(self, prefix):
        node = self.root
        for c in prefix:
            if c not in node:
                return 0
            node = node[c]
        return node["#"] if prefix else sum(self.values.values())


class SlowMapSum:
    def __init__(self):
        self.values = {}

    def insert(self, key, val):
        self.values[key] = val

    def sum(self, prefix):
        return sum(v for k, v in self.values.items() if k.startswith(prefix))


# Advanced


def max_xor_pair(nums):
    bits = max(nums).bit_length() if nums else 0
    trie, best = {}, 0
    for n in nums:
        node = trie
        for b in range(bits - 1, -1, -1):
            node = node.setdefault((n >> b) & 1, {})
        node, value = trie, 0
        for b in range(bits - 1, -1, -1):
            want = 1 - ((n >> b) & 1)
            if want in node:
                value |= 1 << b
                node = node[want]
            else:
                node = node[1 - want]
        best = max(best, value)
    return best


def concatenated_words(words_):
    trie = _Trie()
    for w in words_:
        trie.add(w)
    out = []
    for w in words_:
        # pieces[i]: the most words that join to make w[:i] (None if w[:i] cannot be made).
        pieces = [0] + [None] * len(w)
        for start in range(len(w)):
            if pieces[start] is None:
                continue
            node = trie.root
            for end in range(start, len(w)):
                node = node.get(w[end])
                if node is None:
                    break
                if "$" in node:
                    pieces[end + 1] = max(pieces[end + 1] or 0, pieces[start] + 1)
        if (pieces[len(w)] or 0) >= 2:
            out.append(w)
    return out


def slow_concatenated(words_):
    known = set(w for w in words_ if w)

    def made_of(w, need_two):
        if not w:
            return not need_two
        return any(w[:i] in known and (i < len(w) or not need_two) and made_of(w[i:], False) for i in range(1, len(w) + 1))

    return [w for w in words_ if w and any(w[:i] in known and made_of(w[i:], False) for i in range(1, len(w)) )]


def palindrome_pairs(words_):
    index = {w: i for i, w in enumerate(words_)}
    out = set()
    for i, w in enumerate(words_):
        for cut in range(len(w) + 1):
            left, right = w[:cut], w[cut:]
            if left == left[::-1]:
                j = index.get(right[::-1])
                if j is not None and j != i:
                    out.add((j, i))
            if right == right[::-1]:
                j = index.get(left[::-1])
                if j is not None and j != i:
                    out.add((i, j))
    return [list(p) for p in out]


class StreamChecker:
    def __init__(self, words_):
        self.trie, self.typed = {}, []
        self.longest = max(map(len, words_))
        for w in words_:
            node = self.trie
            for c in reversed(w):
                node = node.setdefault(c, {})
            node["$"] = True

    def query(self, letter):
        self.typed.append(letter)
        node = self.trie
        for c in reversed(self.typed[-self.longest:]):
            node = node.get(c)
            if node is None:
                return False
            if "$" in node:
                return True
        return False


class SlowStream:
    def __init__(self, words_):
        self.words, self.typed = words_, ""

    def query(self, letter):
        self.typed += letter
        return any(self.typed.endswith(w) for w in self.words)


def count_distinct_substrings(s):
    trie, count = {}, 0
    for start in range(len(s)):
        node = trie
        for c in s[start:]:
            if c not in node:
                node[c] = {}
                count += 1
            node = node[c]
    return count


def _stream_case(rng):
    vocab = [word(rng, 3, "abc", n_min=1) for _ in range(rng.randint(1, 4))]
    letters = [[c] for c in word(rng, 12, "abc", n_min=1)]
    return [["StreamChecker"] + ["query"] * len(letters), [[vocab]] + letters]


def _dictionary_case(rng):
    ops, args = ["WordDictionary"], [[]]
    for _ in range(rng.randint(1, 14)):
        if rng.random() < 0.5:
            ops.append("add_word")
            args.append([word(rng, 3, "ab", n_min=1)])
        else:
            ops.append("search")
            args.append([word(rng, 3, "ab.", n_min=1)])
    return [ops, args]


def _trie_case(rng):
    ops, args = ["Trie"], [[]]
    for _ in range(rng.randint(1, 14)):
        op = rng.choice(["insert", "search", "starts_with"])
        ops.append(op)
        args.append([word(rng, 3, "ab", n_min=1)])
    return [ops, args]


def _map_sum_case(rng):
    ops, args = ["MapSum"], [[]]
    for _ in range(rng.randint(1, 12)):
        if rng.random() < 0.5:
            ops.append("insert")
            args.append([word(rng, 3, "ab", n_min=1), rng.randint(0, 9)])
        else:
            ops.append("sum")
            args.append([word(rng, 2, "ab", n_min=1)])
    return [ops, args]


_PRODUCTS = ["mobile", "mouse", "moneypot", "monitor", "mousepad"]
_MANY = ["".join("abcd"[(i >> (2 * j)) & 3] for j in range(6)) for i in range(4096)]

SPECS = [
    Spec(
        id="longest-common-prefix", title="Longest Common Prefix", difficulty="beginner", topic="trie",
        tags=(T, "strings"), function="longest_common_prefix", params=("strs",),
        statement="Return the longest string that every word in `strs` starts with (an empty string if there is none).",
        constraints=("1 ≤ len(strs) ≤ 200", "0 ≤ len(strs[i]) ≤ 200"),
        examples=(ex([["flower", "flow", "flight"]], "fl"), ex([["dog", "racecar", "car"]], "")),
        tests=([["alone"]], [["", "a"]], [["ab", "a"]], [["interview" * 20 + str(i % 10) for i in range(200)]]),
        solve=longest_common_prefix, brute=slow_common_prefix, gen=lambda r: [words(r, 4, 4, "ab") or ["a"]],
    ),
    Spec(
        id="count-words-with-prefix", title="Count Words With a Prefix", difficulty="beginner", topic="trie",
        tags=(T, "strings"), function="count_with_prefix", params=("words", "prefix"),
        statement="Return how many words in `words` start with `prefix` (every word starts with the empty prefix).",
        constraints=("1 ≤ len(words) ≤ 5,000", "0 ≤ len(prefix) ≤ 100"),
        examples=(ex([["pay", "attention", "practice", "attend"], "at"], 2), ex([["leetcode", "win", "loops", "success"], "code"], 0)),
        tests=([["a"], ""], [["ab", "ab"], "ab"], [["abc"], "abcd"], [_MANY, "ab"]),
        solve=count_with_prefix, brute=lambda ws, p: sum(w.startswith(p) for w in ws),
        gen=lambda r: [words(r, 6, 3, "ab") or ["a"], word(r, 2, "ab")],
    ),
    Spec(
        id="prefix-lookups", title="Does Any Word Start With This?", difficulty="beginner", topic="trie",
        tags=(T, "strings"), function="prefix_hits", params=("words", "queries"),
        statement=(
            "A search box checks each query against a list of dish names. For each query in `queries`, return "
            "true if some word in `words` starts with it."
        ),
        constraints=("1 ≤ len(words), len(queries) ≤ 5,000",),
        examples=(ex([["apple", "app", "banana"], ["ap", "ban", "cat"]], [True, True, False]),),
        tests=([["a"], ["a", "b", ""]], [["abc"], ["abcd", "ab"]], [["x", "xy"], ["xy", "xyz"]], [_MANY, _MANY[::7] + ["e", "ae"]]),
        solve=prefix_hits, brute=lambda ws, qs: [any(w.startswith(q) for w in ws) for q in qs],
        gen=lambda r: [words(r, 5, 3, "ab") or ["a"], words(r, 5, 3, "ab")],
    ),
    Spec(
        id="longest-buildable-word", title="Longest Word Built One Letter at a Time", difficulty="beginner",
        topic="trie", tags=(T, "strings"), function="longest_buildable_word", params=("words",),
        statement=(
            "Return the longest word in `words` that can be built one letter at a time, where every prefix "
            "along the way is also in `words`. With a tie, return the alphabetically smallest; with none, an "
            "empty string."
        ),
        constraints=("1 ≤ len(words) ≤ 1,000", "1 ≤ len(words[i]) ≤ 30"),
        examples=(ex([["w", "wo", "wor", "worl", "world"]], "world"), ex([["a", "banana", "app", "appl", "ap", "apply", "apple"]], "apple")),
        tests=([["b"]], [["ab"]], [["a", "b", "ab", "ba"]], [[("abcd" * 8)[:i] for i in range(1, 31)] + _MANY[:900]]),
        solve=longest_buildable_word, brute=slow_buildable, gen=lambda r: [words(r, 8, 3, "ab") or ["a"]],
    ),
    Spec(
        id="prefix-count-per-word", title="How Many Words Share Each Word's Start", difficulty="beginner",
        topic="trie", tags=(T, "strings"), function="prefix_counts", params=("words",),
        statement="For each word in `words`, return how many words in the list (itself included) start with it.",
        constraints=("1 ≤ len(words) ≤ 5,000",),
        examples=(ex([["a", "ab", "abc", "b"]], [3, 2, 1, 1]), ex([["go", "go"]], [2, 2])),
        tests=([["x"]], [["ab", "a"]], [["aa", "a", "aaa"]], [_MANY]),
        solve=prefix_counts, brute=lambda ws: [sum(v.startswith(w) for v in ws) for w in ws],
        gen=lambda r: [words(r, 6, 3, "ab") or ["a"]],
    ),
    Spec(
        id="implement-trie", title="Implement a Trie", difficulty="intermediate", topic="trie",
        tags=(T, "design"), kind="design", function="Trie", params=(),
        methods=(("insert", ("word",)), ("search", ("word",)), ("starts_with", ("prefix",))),
        statement=(
            "Build a prefix tree. `insert(word)` adds a word; `search(word)` returns true if that exact word was "
            "inserted; `starts_with(prefix)` returns true if any inserted word starts with `prefix`."
        ),
        constraints=("1 ≤ len(word), len(prefix) ≤ 2,000", "up to 30,000 calls"),
        examples=(
            ex(
                [["Trie", "insert", "search", "search", "starts_with", "insert", "search"],
                 [[], ["apple"], ["apple"], ["app"], ["app"], ["app"], ["app"]]],
                [None, None, True, False, True, None, True],
            ),
        ),
        tests=(
            [["Trie", "search"], [[], ["a"]]],
            [["Trie", "insert", "starts_with", "search"], [[], ["ab"], ["ab"], ["a"]]],
            [["Trie", "insert", "insert", "search", "starts_with"], [[], ["a"], ["abc"], ["ab"], ["abc"]]],
            [["Trie"] + ["insert", "search", "starts_with"] * 1500,
             [[]] + [a for w in _MANY[:1500] for a in ([w], [w[::-1]], [w[:3]])]],
        ),
        solve=Trie, brute=SlowTrie, gen=_trie_case,
    ),
    Spec(
        id="replace-with-roots", title="Shorten Words to Their Roots", difficulty="intermediate", topic="trie",
        tags=(T, "strings"), function="replace_with_roots", params=("roots", "sentence"),
        statement=(
            "Replace each word of `sentence` that starts with one of the `roots` by the shortest such root. "
            "Words are separated by single spaces."
        ),
        constraints=("1 ≤ len(roots) ≤ 1,000", "1 ≤ len(sentence) ≤ 100,000"),
        examples=(ex([["cat", "bat", "rat"], "the cattle was rattled by the battery"], "the cat was rat by the bat"),
                  ex([["a", "b", "c"], "aadsfasf absbs bbab cadsfafs"], "a a b c")),
        tests=([["x"], "x"], [["ab", "a"], "abc"], [["abc"], "ab abc abcd"], [["a" * 50, "b"], " ".join(_MANY)]),
        solve=replace_with_roots, brute=slow_roots,
        gen=lambda r: [words(r, 4, 3, "ab") or ["a"], " ".join(words(r, 5, 4, "ab") or ["b"])],
    ),
    Spec(
        id="search-suggestions", title="Search Box Suggestions", difficulty="intermediate", topic="trie",
        tags=(T, "strings", "sorting"), function="search_suggestions", params=("products", "search_word"),
        statement=(
            "A shopping app suggests products as you type. After each letter of `search_word`, return up to "
            "three products that start with what has been typed so far, in alphabetical order."
        ),
        constraints=("1 ≤ len(products) ≤ 1,000", "1 ≤ len(search_word) ≤ 1,000"),
        examples=(
            ex([_PRODUCTS, "mouse"], [["mobile", "moneypot", "monitor"], ["mobile", "moneypot", "monitor"],
                                      ["mouse", "mousepad"], ["mouse", "mousepad"], ["mouse", "mousepad"]]),
            ex([["havana"], "tatiana"], [[], [], [], [], [], [], []]),
        ),
        tests=([["a"], "a"], [["ab", "ab"], "abc"], [["bags", "baggage", "banner", "box", "cloths"], "bags"], [_MANY[:1000], "abcd" * 3]),
        solve=search_suggestions, brute=slow_suggestions,
        gen=lambda r: [words(r, 7, 3, "ab") or ["a"], word(r, 4, "ab", n_min=1)],
    ),
    Spec(
        id="wildcard-word-dictionary", title="Word Dictionary With Wildcards", difficulty="intermediate", topic="trie",
        tags=(T, "design", "dfs"), kind="design", function="WordDictionary", params=(),
        methods=(("add_word", ("word",)), ("search", ("pattern",))),
        statement=(
            "Design a dictionary. `add_word(word)` stores a word. `search(pattern)` returns true if a stored "
            "word matches `pattern`, where `.` matches any one letter."
        ),
        constraints=("1 ≤ len(word), len(pattern) ≤ 25", "at most 2 dots per pattern", "up to 10,000 calls"),
        examples=(
            ex(
                [["WordDictionary", "add_word", "add_word", "add_word", "search", "search", "search", "search"],
                 [[], ["bad"], ["dad"], ["mad"], ["pad"], ["bad"], [".ad"], ["b.."]]],
                [None, None, None, None, False, True, True, True],
            ),
        ),
        tests=(
            [["WordDictionary", "search"], [[], ["."]]],
            [["WordDictionary", "add_word", "search", "search"], [[], ["a"], ["."], [".."]]],
            [["WordDictionary", "add_word", "search", "search"], [[], ["ab"], ["a."], [".b."]]],
            [["WordDictionary"] + ["add_word"] * 2000 + ["search"] * 1000,
             [[]] + [[w] for w in _MANY[:2000]] + [[w[:2] + ".." + w[4:]] for w in _MANY[1000:2000]]],
        ),
        solve=WordDictionary, brute=SlowDictionary, gen=_dictionary_case,
    ),
    Spec(
        id="prefix-value-sums", title="Sum of Values by Prefix", difficulty="intermediate", topic="trie",
        tags=(T, "design", "hashing"), kind="design", function="MapSum", params=(),
        methods=(("insert", ("key", "val")), ("sum", ("prefix",))),
        statement=(
            "Design a map from strings to numbers. `insert(key, val)` sets the key's value (replacing an old one). "
            "`sum(prefix)` returns the total value of all keys that start with `prefix`."
        ),
        constraints=("1 ≤ len(key), len(prefix) ≤ 50", "up to 10,000 calls"),
        examples=(
            ex([["MapSum", "insert", "sum", "insert", "sum"], [[], ["apple", 3], ["ap"], ["app", 2], ["ap"]]],
               [None, None, 3, None, 5]),
        ),
        tests=(
            [["MapSum", "sum"], [[], ["a"]]],
            [["MapSum", "insert", "insert", "sum"], [[], ["a", 3], ["a", 1], ["a"]]],
            [["MapSum", "insert", "insert", "sum", "sum"], [[], ["ab", 2], ["b", 5], ["a"], ["b"]]],
            [["MapSum"] + ["insert", "sum"] * 2000, [[]] + [a for i in range(2000) for a in ([_MANY[i], i % 97], [_MANY[i][:2]])]],
        ),
        solve=MapSum, brute=SlowMapSum, gen=_map_sum_case,
    ),
    Spec(
        id="max-xor-pair", title="Largest XOR of Two Numbers", difficulty="advanced", topic="trie",
        tags=(T, "bit manipulation"), function="max_xor_pair", params=("nums",),
        statement="Return the largest value of `nums[i] XOR nums[j]` over all pairs (i may equal j). Aim for O(n · bits).",
        constraints=("1 ≤ len(nums) ≤ 20,000", "0 ≤ nums[i] ≤ 2^31 - 1"),
        examples=(ex([[3, 10, 5, 25, 2, 8]], 28, "5 XOR 25 = 28."), ex([[14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70]], 127)),
        tests=([[0]], [[7]], [[1, 2]], [[(i * 2654435761) % (2**31) for i in range(20000)]]),
        solve=max_xor_pair, brute=lambda nums: max(a ^ b for a in nums for b in nums),
        gen=lambda r: [ints(r, 10, 0, 1000, n_min=1)],
    ),
    Spec(
        id="concatenated-words", title="Words Made of Other Words", difficulty="advanced", topic="trie",
        tags=(T, "dynamic programming", "strings"), function="concatenated_words", params=("words",),
        compare="any_order",
        statement=(
            "Return every word in `words` (distinct words) that is made by joining two or more shorter words "
            "from the same list (a word may be used more than once), in any order."
        ),
        constraints=("1 ≤ len(words) ≤ 5,000", "1 ≤ len(words[i]) ≤ 30"),
        examples=(
            ex([["cat", "cats", "catsdogcats", "dog", "dogcatsdog", "hippopotamuses", "rat", "ratcatdogcat"]],
               ["catsdogcats", "dogcatsdog", "ratcatdogcat"]),
            ex([["cat", "dog", "catdog"]], ["catdog"]),
        ),
        tests=([["a"]], [["a", "aa", "aaa"]], [["ab", "ba", "aba", "abba"]], [list(dict.fromkeys(["a", "b"] + _MANY[:3000]))]),
        solve=concatenated_words, brute=slow_concatenated,
        gen=lambda r: [list(dict.fromkeys(words(r, 7, 4, "ab") or ["a"]))],
    ),
    Spec(
        id="palindrome-pairs", title="Pairs That Make Palindromes", difficulty="advanced", topic="trie",
        tags=(T, "hashing", "strings"), function="palindrome_pairs", params=("words",), compare="any_order",
        statement=(
            "`words` are distinct. Return every pair of positions [i, j] (i ≠ j) such that `words[i] + words[j]` "
            "is a palindrome, in any order. Aim for better than checking every pair."
        ),
        constraints=("1 ≤ len(words) ≤ 5,000", "0 ≤ len(words[i]) ≤ 300"),
        examples=(ex([["abcd", "dcba", "lls", "s", "sssll"]], [[0, 1], [1, 0], [3, 2], [2, 4]]), ex([["a", ""]], [[0, 1], [1, 0]])),
        tests=([["x"]], [["ab", "ba"]], [["a", "b", "ab"]], [list(dict.fromkeys(_MANY[:2500] + [w[::-1] for w in _MANY[:200]]))]),
        solve=palindrome_pairs,
        brute=lambda ws: [[i, j] for i, j in itertools.permutations(range(len(ws)), 2) if (ws[i] + ws[j]) == (ws[i] + ws[j])[::-1]],
        gen=lambda r: [list(dict.fromkeys(words(r, 6, 3, "ab", n_min=0) or ["a"]))],
    ),
    Spec(
        id="stream-suffix-checker", title="Watch a Letter Stream for Words", difficulty="advanced", topic="trie",
        tags=(T, "design", "strings"), kind="design", function="StreamChecker", params=("words",),
        methods=(("query", ("letter",)),),
        statement=(
            "Letters arrive one at a time. `StreamChecker(words)` sets the words to watch for. Each `query(letter)` "
            "adds a letter and returns true if the letters received so far end with one of the words."
        ),
        constraints=("1 ≤ len(words) ≤ 2,000", "1 ≤ len(words[i]) ≤ 200", "up to 40,000 queries"),
        examples=(
            ex([["StreamChecker"] + ["query"] * 12, [[["cd", "f", "kl"]]] + [[c] for c in "abcdefghijkl"]],
               [None, False, False, False, True, False, True, False, False, False, False, False, True]),
        ),
        tests=(
            [["StreamChecker", "query"], [[["a"]], ["a"]]],
            [["StreamChecker", "query", "query"], [[["ab", "b"]], ["a"], ["b"]]],
            [["StreamChecker", "query", "query", "query"], [[["aaa"]], ["a"], ["a"], ["a"]]],
            [["StreamChecker"] + ["query"] * 8000, [[_MANY[:1500]]] + [["abcd"[(i * 7) % 4]] for i in range(8000)]],
        ),
        solve=StreamChecker, brute=SlowStream, gen=_stream_case,
    ),
    Spec(
        id="count-distinct-substrings", title="Count Distinct Substrings", difficulty="advanced", topic="trie",
        tags=(T, "strings"), function="count_distinct_substrings", params=("s",),
        statement="Return how many different non-empty substrings `s` has.",
        constraints=("1 ≤ len(s) ≤ 1,000",),
        examples=(ex(["abab"], 7, "a, b, ab, ba, aba, bab, abab."), ex(["aaa"], 3)),
        tests=(["a"], ["ab"], ["abcabc"], ["".join("abcde"[(i * i) % 5] for i in range(1000))]),
        solve=count_distinct_substrings,
        brute=lambda s: len({s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)}),
        gen=lambda r: [word(r, 10, "ab", n_min=1)],
    ),
]
