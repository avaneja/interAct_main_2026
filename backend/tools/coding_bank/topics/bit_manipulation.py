"""Bit manipulation (more of them; the first one is in core.py)."""

import itertools
from collections import Counter, deque
from functools import lru_cache

from tools.coding_bank.kit import ints, word, words
from tools.coding_bank.spec import Spec, ex

T = "bit manipulation"


def single_number(nums):
    out = 0
    for n in nums:
        out ^= n
    return out


def _pairs_and_one(rng, times=2):
    values = rng.sample(range(-20, 20), rng.randint(1, 5))
    nums = [values[0]] + [v for v in values[1:] for _ in range(times)]
    rng.shuffle(nums)
    return [nums]


def count_ones(n):
    count = 0
    while n:
        n &= n - 1
        count += 1
    return count


def reverse_bits(n):
    out = 0
    for _ in range(32):
        out, n = (out << 1) | (n & 1), n >> 1
    return out


def missing_number(nums):
    out = len(nums)
    for i, n in enumerate(nums):
        out ^= i ^ n
    return out


def _missing(rng):
    n = rng.randint(1, 9)
    nums = list(range(n + 1))
    nums.remove(rng.randint(0, n))
    rng.shuffle(nums)
    return [nums]


def counting_bits(n):
    bits = [0] * (n + 1)
    for i in range(1, n + 1):
        bits[i] = bits[i >> 1] + (i & 1)
    return bits


def single_among_triples(nums):
    ones = twos = 0
    for n in nums:
        ones = (ones ^ n) & ~twos
        twos = (twos ^ n) & ~ones
    return ones


def total_hamming(nums):
    total, n = 0, len(nums)
    for bit in range(32):
        ones = sum((x >> bit) & 1 for x in nums)
        total += ones * (n - ones)
    return total


def two_singles(nums):
    both = 0
    for n in nums:
        both ^= n
    low = both & -both
    a = 0
    for n in nums:
        if n & low:
            a ^= n
    return sorted([a, both ^ a])


def _two_singles(rng):
    values = rng.sample(range(-20, 20), rng.randint(2, 6))
    nums = values[:2] + [v for v in values[2:] for _ in range(2)]
    rng.shuffle(nums)
    return [nums]


def add_without_plus(a, b):
    mask = 0xFFFFFFFF
    while b & mask:
        a, b = (a ^ b) & mask, ((a & b) << 1) & mask
    a &= mask
    return a if a <= 0x7FFFFFFF else ~(a ^ mask)


def range_and(left, right):
    shift = 0
    while left != right:
        left, right, shift = left >> 1, right >> 1, shift + 1
    return left << shift


def slow_range_and(left, right):
    out = left
    for n in range(left, right + 1):
        out &= n
    return out


def max_word_product(words_):
    masks = {}
    for w in words_:
        mask = 0
        for c in w:
            mask |= 1 << (ord(c) - 97)
        masks[mask] = max(masks.get(mask, 0), len(w))
    return max((masks[a] * masks[b] for a, b in itertools.combinations(masks, 2) if a & b == 0), default=0)


def shortest_tour(graph):
    n = len(graph)
    full = (1 << n) - 1
    queue = deque((i, 1 << i, 0) for i in range(n))
    seen = {(i, 1 << i) for i in range(n)}
    while queue:
        node, mask, steps = queue.popleft()
        if mask == full:
            return steps
        for nxt in graph[node]:
            state = (nxt, mask | 1 << nxt)
            if state not in seen:
                seen.add(state)
                queue.append((nxt, state[1], steps + 1))
    return -1


def slow_tour(graph):
    n = len(graph)
    dist = [[0 if i == j else float("inf") for j in range(n)] for i in range(n)]
    for i, edges in enumerate(graph):
        for j in edges:
            dist[i][j] = 1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
    return min(sum(dist[a][b] for a, b in zip(order, order[1:])) for order in itertools.permutations(range(n)))


def _connected_graph(rng):
    n = rng.randint(1, 6)
    edges = {(i, rng.randrange(i)) for i in range(1, n)}
    for _ in range(rng.randint(0, n)):
        a, b = rng.sample(range(n), 2) if n > 1 else (0, 0)
        if a != b:
            edges.add((max(a, b), min(a, b)))
    graph = [[] for _ in range(n)]
    for a, b in edges:
        graph[a].append(b)
        graph[b].append(a)
    return [[sorted(g) for g in graph]]


def min_xor_sum(a, b):
    n = len(b)

    @lru_cache(maxsize=None)
    def best(i, used):
        if i == len(a):
            return 0
        return min((a[i] ^ b[j]) + best(i + 1, used | 1 << j) for j in range(n) if not used >> j & 1)

    return best(0, 0)


def puzzle_counts(words_, puzzles):
    counts = Counter()
    for w in words_:
        mask = 0
        for c in w:
            mask |= 1 << (ord(c) - 97)
        if bin(mask).count("1") <= 7:
            counts[mask] += 1
    out = []
    for p in puzzles:
        first, rest = 1 << (ord(p[0]) - 97), [1 << (ord(c) - 97) for c in p[1:]]
        total = 0
        for size in range(len(rest) + 1):
            for chosen in itertools.combinations(rest, size):
                total += counts.get(first | sum(chosen), 0)
        out.append(total)
    return out


def slow_puzzles(words_, puzzles):
    return [sum(p[0] in w and set(w) <= set(p) for w in words_) for p in puzzles]


def _puzzles(rng):
    letters = "abcdefg"
    puzzles = ["".join(rng.sample(letters, rng.randint(1, 4))) for _ in range(rng.randint(1, 4))]
    return [words(rng, 6, 4, letters), puzzles]


_WAVE = [(i * 7919) % 10007 for i in range(10000)]

SPECS = [
    Spec(
        id="single-number", title="The Value Without a Twin", difficulty="beginner", topic="bit-manipulation",
        tags=(T, "xor"), function="single_number", params=("nums",),
        statement="Every value in `nums` appears twice except one. Return it, in O(n) time and O(1) extra space.",
        constraints=("1 ≤ len(nums) ≤ 30,000", "len(nums) is odd"),
        examples=(ex([[2, 2, 1]], 1), ex([[4, 1, 2, 1, 2]], 4)),
        tests=([[1]], [[-3, 5, 5]], [[0, 7, 7]], [[i for i in range(1, 10000) for _ in range(2)] + [-1]]),
        solve=single_number, brute=lambda nums: next(n for n in nums if nums.count(n) == 1), gen=_pairs_and_one,
    ),
    Spec(
        id="count-one-bits", title="Count the 1 Bits", difficulty="beginner", topic="bit-manipulation",
        tags=(T,), function="count_ones", params=("n",),
        statement="Return how many 1 bits the non-negative integer `n` has in binary.",
        constraints=("0 ≤ n ≤ 2^31 - 1",),
        examples=(ex([11], 3, "11 is 1011."), ex([128], 1)),
        tests=([0], [1], [255], [2**31 - 1]),
        solve=count_ones, brute=lambda n: bin(n).count("1"), gen=lambda r: [r.randint(0, 2**31 - 1)],
    ),
    Spec(
        id="reverse-bits", title="Reverse 32 Bits", difficulty="beginner", topic="bit-manipulation",
        tags=(T,), function="reverse_bits", params=("n",),
        statement="Treat `n` as a 32-bit unsigned number. Return the number with its 32 bits in reverse order.",
        constraints=("0 ≤ n ≤ 2^32 - 1",),
        examples=(ex([43261596], 964176192), ex([1], 2147483648)),
        tests=([0], [2**32 - 1], [2], [4294967293]),
        solve=reverse_bits, brute=lambda n: int(format(n, "032b")[::-1], 2), gen=lambda r: [r.randint(0, 2**32 - 1)],
    ),
    Spec(
        id="missing-number", title="The Missing Number", difficulty="beginner", topic="bit-manipulation",
        tags=(T, "xor", "math"), function="missing_number", params=("nums",),
        statement="`nums` holds n distinct numbers from 0 to n, so exactly one is missing. Return it in O(n) time and O(1) space.",
        constraints=("1 ≤ n ≤ 30,000",),
        examples=(ex([[3, 0, 1]], 2), ex([[0, 1]], 2), ex([[9, 6, 4, 2, 3, 5, 7, 0, 1]], 8)),
        tests=([[0]], [[1]], [[1, 2]], [list(range(30001))[:12345] + list(range(30001))[12346:]]),
        solve=missing_number, brute=lambda nums: next(i for i in range(len(nums) + 1) if i not in nums), gen=_missing,
    ),
    Spec(
        id="counting-bits", title="1 Bits of Every Number up to N", difficulty="intermediate", topic="bit-manipulation",
        tags=(T, "dynamic programming"), function="counting_bits", params=("n",),
        statement="Return a list where position i (0 ≤ i ≤ n) holds the number of 1 bits in i. Aim for O(n).",
        constraints=("0 ≤ n ≤ 100,000",),
        examples=(ex([2], [0, 1, 1]), ex([5], [0, 1, 1, 2, 1, 2])),
        tests=([0], [1], [16], [30000]),
        solve=counting_bits, brute=lambda n: [bin(i).count("1") for i in range(n + 1)], gen=lambda r: [r.randint(0, 200)],
    ),
    Spec(
        id="single-among-triples", title="The Value Seen Once Among Triples", difficulty="intermediate",
        topic="bit-manipulation", tags=(T,), function="single_among_triples", params=("nums",),
        statement="Every value appears three times except one, which appears once. Return it in O(n) time and O(1) extra space.",
        constraints=("1 ≤ len(nums) ≤ 30,000", "-2^31 ≤ nums[i] ≤ 2^31 - 1"),
        examples=(ex([[2, 2, 3, 2]], 3), ex([[0, 1, 0, 1, 0, 1, 99]], 99)),
        tests=([[5]], [[-2, -2, 1, -2]], [[-4, 3, 3, 3]], [[i for i in range(1, 9000) for _ in range(3)] + [-123456]]),
        solve=single_among_triples,  # Python's integers act as two's complement, so negatives work as they are.
        brute=lambda nums: next(n for n in nums if nums.count(n) == 1), gen=lambda r: _pairs_and_one(r, times=3),
    ),
    Spec(
        id="total-hamming-distance", title="Sum of Bit Differences Over All Pairs", difficulty="intermediate",
        topic="bit-manipulation", tags=(T, "math"), function="total_hamming", params=("nums",),
        statement="The Hamming distance of two numbers is how many bit positions differ. Return the sum over all pairs in `nums`, in O(n · bits).",
        constraints=("1 ≤ len(nums) ≤ 10,000", "0 ≤ nums[i] ≤ 10^9"),
        examples=(ex([[4, 14, 2]], 6), ex([[4, 14, 4]], 4)),
        tests=([[1]], [[0, 1]], [[7, 7]], [[(i * 7919) % 10**9 for i in range(10000)]]),
        solve=total_hamming, brute=lambda nums: sum(bin(a ^ b).count("1") for a, b in itertools.combinations(nums, 2)),
        gen=lambda r: [ints(r, 8, 0, 64, n_min=1)],
    ),
    Spec(
        id="two-singles", title="The Two Values Without Twins", difficulty="intermediate", topic="bit-manipulation",
        tags=(T, "xor"), function="two_singles", params=("nums",),
        statement="Every value appears twice except two, which appear once. Return those two in increasing order, using O(1) extra space.",
        constraints=("2 ≤ len(nums) ≤ 30,000",),
        examples=(ex([[1, 2, 1, 3, 2, 5]], [3, 5]), ex([[-1, 0]], [-1, 0])),
        tests=([[0, 1]], [[2, 7, 2, 3]], [[-5, -6, 4, 4]], [[i for i in range(1, 9000) for _ in range(2)] + [-77, 10**6]]),
        solve=two_singles, brute=lambda nums: sorted(n for n in nums if nums.count(n) == 1), gen=_two_singles,
    ),
    Spec(
        id="add-without-plus", title="Add Without + or -", difficulty="intermediate", topic="bit-manipulation",
        tags=(T, "math"), function="add_without_plus", params=("a", "b"),
        statement=(
            "Return a + b without using + or -. Use 32-bit two's-complement arithmetic (in Python, mask to 32 bits "
            "and convert back to a signed value)."
        ),
        constraints=("-1,000 ≤ a, b ≤ 1,000",),
        examples=(ex([1, 2], 3), ex([2, 3], 5), ex([-1, 1], 0)),
        tests=([0, 0], [-5, -7], [1000, -1000], [-1000, 999]),
        solve=add_without_plus, brute=lambda a, b: a + b, gen=lambda r: [r.randint(-1000, 1000), r.randint(-1000, 1000)],
    ),
    Spec(
        id="range-bitwise-and", title="AND of Every Number in a Range", difficulty="advanced", topic="bit-manipulation",
        tags=(T,), function="range_and", params=("left", "right"),
        statement="Return the bitwise AND of every integer from `left` to `right` inclusive, in O(bits).",
        constraints=("0 ≤ left ≤ right ≤ 2^31 - 1",),
        examples=(ex([5, 7], 4), ex([0, 0], 0), ex([1, 2147483647], 0)),
        tests=([7, 7], [6, 7], [12, 15], [1073741824, 2147483647]),
        solve=range_and, brute=slow_range_and, brute_tests=False,
        gen=lambda r: (lambda a: [a, a + r.randint(0, 40)])(r.randint(0, 500)),
    ),
    Spec(
        id="max-word-length-product", title="Two Words With No Shared Letters", difficulty="advanced",
        topic="bit-manipulation", tags=(T, "bitmask", "strings"), function="max_word_product", params=("words",),
        statement="Return the largest len(a) × len(b) over pairs of words in `words` that share no letter, or 0 if no pair qualifies.",
        constraints=("2 ≤ len(words) ≤ 1,000", "1 ≤ len(words[i]) ≤ 1,000", "lowercase letters"),
        examples=(ex([["abcw", "baz", "foo", "bar", "xtfn", "abcdef"]], 16, "\"abcw\" and \"xtfn\"."), ex([["a", "aa", "aaa", "aaaa"]], 0)),
        tests=([["a", "b"]], [["ab", "ba"]], [["abc", "d", "de", "fgh"]], [["".join(chr(97 + (i * j) % 26) for j in range(1 + i % 30)) for i in range(1000)]]),
        solve=max_word_product,
        brute=lambda ws: max((len(a) * len(b) for a, b in itertools.combinations(ws, 2) if not set(a) & set(b)), default=0),
        gen=lambda r: [words(r, 6, 4, "abcdef") + ["a", "b"]],
    ),
    Spec(
        id="shortest-tour-all-nodes", title="Shortest Walk Visiting Every Stop", difficulty="advanced",
        topic="bit-manipulation", tags=(T, "bitmask", "bfs", "graphs"), function="shortest_tour", params=("graph",),
        statement=(
            "A delivery van must visit every stop of a connected network. graph[i] lists the stops joined to stop i. "
            "Start and finish anywhere, revisit stops and roads as needed. Return the fewest roads driven."
        ),
        constraints=("1 ≤ n ≤ 12", "the graph is connected and undirected"),
        examples=(ex([[[1, 2, 3], [0], [0], [0]]], 4), ex([[[1], [0, 2, 4], [1, 3, 4], [2], [1, 2]]], 4)),
        tests=([[[]]], [[[1], [0]]], [[[1], [0, 2], [1]]], [[[(i + 1) % 12, (i - 1) % 12] for i in range(12)]]),
        solve=shortest_tour, brute=slow_tour, brute_tests=False, gen=_connected_graph,
    ),
    Spec(
        id="min-xor-pairing", title="Pair Up Two Lists for the Smallest XOR Sum", difficulty="advanced",
        topic="bit-manipulation", tags=(T, "bitmask", "dynamic programming"), function="min_xor_sum", params=("a", "b"),
        statement=(
            "`a` and `b` have the same length n. Rearrange `b` to make the sum of a[i] XOR b[i] as small as possible, "
            "and return that sum. Aim for O(n · 2^n)."
        ),
        constraints=("1 ≤ n ≤ 14", "0 ≤ a[i], b[i] ≤ 10^7"),
        examples=(ex([[1, 2], [2, 3]], 2), ex([[1, 0, 3], [5, 3, 4]], 8)),
        tests=([[0], [0]], [[1], [2]], [[3, 3], [3, 3]], [[(i * 7919) % 10**7 for i in range(14)], [(i * 104729) % 10**7 for i in range(14)]]),
        solve=min_xor_sum, brute=lambda a, b: min(sum(x ^ y for x, y in zip(a, p)) for p in itertools.permutations(b)),
        brute_tests=False, gen=lambda r: (lambda n: [ints(r, n, 0, 20, n_min=n), ints(r, n, 0, 20, n_min=n)])(r.randint(1, 6)),
    ),
    Spec(
        id="words-for-each-puzzle", title="Valid Words for Each Puzzle", difficulty="advanced", topic="bit-manipulation",
        tags=(T, "bitmask", "hashing"), function="puzzle_counts", params=("words", "puzzles"),
        statement=(
            "A word is valid for a puzzle if it contains the puzzle's first letter and every letter of the word is in "
            "the puzzle. For each puzzle (distinct letters, at most 7), return how many words are valid."
        ),
        constraints=("1 ≤ len(words) ≤ 20,000", "1 ≤ len(puzzles) ≤ 5,000", "puzzles have at most 7 distinct letters"),
        examples=(ex([["aaaa", "asas", "able", "ability", "actt", "actor", "access"], ["aboveyz", "abrodyz", "abslute", "absoryz", "actresz", "gaswxyz"]],
                     [1, 1, 3, 2, 4, 0]),),
        tests=([["a"], ["a"]], [["ab"], ["ba"]], [["abc", "b", "c"], ["bca", "cab"]],
               [["".join(chr(97 + (i * j) % 10) for j in range(1 + i % 6)) for i in range(20000)], ["".join(chr(97 + (i + j) % 10) for j in range(7)) for i in range(500)]]),
        solve=puzzle_counts, brute=slow_puzzles, gen=_puzzles,
    ),
]
