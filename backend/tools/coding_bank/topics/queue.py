"""Queues, deques and monotonic queues."""

import itertools
from collections import Counter, deque

from tools.coding_bank.kit import ints, word
from tools.coding_bank.spec import Spec, ex

T = "queue"


# Beginner


class RecentCounter:
    def __init__(self):
        self.times = deque()

    def ping(self, t):
        self.times.append(t)
        while self.times[0] < t - 3000:
            self.times.popleft()
        return len(self.times)


class SlowCounter:
    def __init__(self):
        self.times = []

    def ping(self, t):
        self.times.append(t)
        return sum(t - 3000 <= x <= t for x in self.times)


class MyQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []

    def push(self, x):
        self.inbox.append(x)

    def _move(self):
        if not self.outbox:
            while self.inbox:
                self.outbox.append(self.inbox.pop())

    def pop(self):
        self._move()
        return self.outbox.pop()

    def peek(self):
        self._move()
        return self.outbox[-1]

    def empty(self):
        return not self.inbox and not self.outbox


class SlowQueue:
    def __init__(self):
        self.items = []

    def push(self, x):
        self.items.append(x)

    def pop(self):
        return self.items.pop(0)

    def peek(self):
        return self.items[0]

    def empty(self):
        return not self.items


def first_negatives(nums, k):
    window, out = deque(), []
    for i, n in enumerate(nums):
        if n < 0:
            window.append(i)
        if window and window[0] <= i - k:
            window.popleft()
        if i >= k - 1:
            out.append(nums[window[0]] if window else 0)
    return out


def ticket_time(tickets, k):
    return sum(min(t, tickets[k]) if i <= k else min(t, tickets[k] - 1) for i, t in enumerate(tickets))


def slow_tickets(tickets, k):
    line, time = deque((t, i) for i, t in enumerate(tickets)), 0
    while True:
        t, i = line.popleft()
        time += 1
        if t == 1:
            if i == k:
                return time
        else:
            line.append((t - 1, i))


def reverse_first_k(queue, k):
    q = deque(queue)
    stack = [q.popleft() for _ in range(k)]
    while stack:
        q.append(stack.pop())
    for _ in range(len(queue) - k):
        q.append(q.popleft())
    return list(q)


# Intermediate


class MyCircularQueue:
    def __init__(self, k):
        self.slots, self.head, self.size = [0] * k, 0, 0

    def en_queue(self, value):
        if self.size == len(self.slots):
            return False
        self.slots[(self.head + self.size) % len(self.slots)] = value
        self.size += 1
        return True

    def de_queue(self):
        if self.size == 0:
            return False
        self.head, self.size = (self.head + 1) % len(self.slots), self.size - 1
        return True

    def front(self):
        return self.slots[self.head] if self.size else -1

    def rear(self):
        return self.slots[(self.head + self.size - 1) % len(self.slots)] if self.size else -1

    def is_empty(self):
        return self.size == 0

    def is_full(self):
        return self.size == len(self.slots)


class SlowCircular:
    def __init__(self, k):
        self.k, self.items = k, []

    def en_queue(self, value):
        if len(self.items) == self.k:
            return False
        self.items.append(value)
        return True

    def de_queue(self):
        if not self.items:
            return False
        self.items.pop(0)
        return True

    def front(self):
        return self.items[0] if self.items else -1

    def rear(self):
        return self.items[-1] if self.items else -1

    def is_empty(self):
        return not self.items

    def is_full(self):
        return len(self.items) == self.k


def rotting_minutes(grid):
    cells = [row[:] for row in grid]
    rotten = deque((r, c) for r, row in enumerate(cells) for c, v in enumerate(row) if v == 2)
    fresh = sum(v == 1 for row in cells for v in row)
    minutes = 0
    while rotten and fresh:
        minutes += 1
        for _ in range(len(rotten)):
            r, c = rotten.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < len(cells) and 0 <= nc < len(cells[0]) and cells[nr][nc] == 1:
                    cells[nr][nc] = 2
                    fresh -= 1
                    rotten.append((nr, nc))
    return -1 if fresh else minutes


def slow_rotting(grid):
    cells, minutes = [row[:] for row in grid], 0
    while True:
        fresh = [(r, c) for r, row in enumerate(cells) for c, v in enumerate(row) if v == 1]
        if not fresh:
            return minutes
        turning = [
            (r, c) for r, c in fresh
            if any(0 <= r + dr < len(cells) and 0 <= c + dc < len(cells[0]) and cells[r + dr][c + dc] == 2
                   for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        ]
        if not turning:
            return -1
        for r, c in turning:
            cells[r][c] = 2
        minutes += 1


def senate_winner(senate):
    radiant = deque(i for i, s in enumerate(senate) if s == "R")
    dire = deque(i for i, s in enumerate(senate) if s == "D")
    n = len(senate)
    while radiant and dire:
        r, d = radiant.popleft(), dire.popleft()
        if r < d:
            radiant.append(r + n)
        else:
            dire.append(d + n)
    return "Radiant" if radiant else "Dire"


def slow_senate(senate):
    alive = list(senate)
    banned = [False] * len(alive)
    while True:
        for i, party in enumerate(alive):
            if banned[i]:
                continue
            rivals = [j for j in range(len(alive)) if not banned[j] and alive[j] != party]
            if not rivals:
                return "Radiant" if party == "R" else "Dire"
            # Ban the next rival after i, going round the circle.
            target = min(rivals, key=lambda j: (j - i) % len(alive))
            banned[target] = True


class MovingAverage:
    def __init__(self, size):
        self.size, self.window, self.total = size, deque(), 0

    def next(self, val):
        self.window.append(val)
        self.total += val
        if len(self.window) > self.size:
            self.total -= self.window.popleft()
        return self.total / len(self.window)


class SlowAverage:
    def __init__(self, size):
        self.size, self.values = size, []

    def next(self, val):
        self.values.append(val)
        last = self.values[-self.size:]
        return sum(last) / len(last)


def first_unique_stream(stream):
    counts, queue, out = Counter(), deque(), []
    for c in stream:
        counts[c] += 1
        queue.append(c)
        while queue and counts[queue[0]] > 1:
            queue.popleft()
        out.append(queue[0] if queue else "#")
    return "".join(out)


def slow_unique_stream(stream):
    out = []
    for i in range(1, len(stream) + 1):
        seen = stream[:i]
        out.append(next((c for c in seen if seen.count(c) == 1), "#"))
    return "".join(out)


# Advanced


def shortest_sum_at_least(nums, k):
    prefix = [0]
    for n in nums:
        prefix.append(prefix[-1] + n)
    best, window = len(nums) + 1, deque()
    for i, p in enumerate(prefix):
        while window and p - prefix[window[0]] >= k:
            best = min(best, i - window.popleft())
        while window and prefix[window[-1]] >= p:
            window.pop()
        window.append(i)
    return best if best <= len(nums) else -1


def slow_shortest(nums, k):
    for length in range(1, len(nums) + 1):
        if any(sum(nums[i:i + length]) >= k for i in range(len(nums) - length + 1)):
            return length
    return -1


def constrained_sum(nums, k):
    best, window = [], deque()
    for i, n in enumerate(nums):
        value = n + max(0, best[window[0]] if window else 0)
        best.append(value)
        while window and best[window[-1]] <= value:
            window.pop()
        window.append(i)
        if window[0] <= i - k:
            window.popleft()
    return max(best)


def slow_constrained(nums, k):
    best = []
    for i, n in enumerate(nums):
        best.append(n + max([0] + best[max(0, i - k):i]))
    return max(best)


def max_equation(points, k):
    window, best = deque(), float("-inf")
    for x, y in points:
        while window and x - window[0][1] > k:
            window.popleft()
        if window:
            best = max(best, window[0][0] + x + y)
        while window and window[-1][0] <= y - x:
            window.pop()
        window.append((y - x, x))
    return best


def slow_equation(points, k):
    return max(
        points[i][1] + points[j][1] + points[j][0] - points[i][0]
        for i, j in itertools.combinations(range(len(points)), 2)
        if points[j][0] - points[i][0] <= k
    )


def _equation_points(rng):
    xs = sorted(rng.sample(range(1, 30), rng.randint(2, 7)))
    k = rng.randint(1, 8)
    points = [[x, rng.randint(-10, 10)] for x in xs]
    if not any(xs[i + 1] - xs[i] <= k for i in range(len(xs) - 1)):
        k = max(xs[i + 1] - xs[i] for i in range(len(xs) - 1))
    return [points, k]


def jump_score(nums, k):
    best, window = [nums[0]], deque([0])
    for i in range(1, len(nums)):
        if window[0] < i - k:
            window.popleft()
        best.append(nums[i] + best[window[0]])
        while window and best[window[-1]] <= best[i]:
            window.pop()
        window.append(i)
    return best[-1]


def slow_jump(nums, k):
    best = [nums[0]]
    for i in range(1, len(nums)):
        best.append(nums[i] + max(best[max(0, i - k):i]))
    return best[-1]


def longest_within_limit(nums, limit):
    high, low, start, best = deque(), deque(), 0, 0
    for end, n in enumerate(nums):
        while high and nums[high[-1]] <= n:
            high.pop()
        while low and nums[low[-1]] >= n:
            low.pop()
        high.append(end)
        low.append(end)
        while nums[high[0]] - nums[low[0]] > limit:
            start += 1
            if high[0] < start:
                high.popleft()
            if low[0] < start:
                low.popleft()
        best = max(best, end - start + 1)
    return best


def slow_limit(nums, limit):
    return max(
        j - i for i in range(len(nums)) for j in range(i + 1, len(nums) + 1) if max(nums[i:j]) - min(nums[i:j]) <= limit
    )


def _ops(rng, name, choices, make, start=None):
    ops, args = [name], [start if start is not None else []]
    for _ in range(rng.randint(1, 14)):
        op = rng.choice(choices)
        ops.append(op)
        args.append(make(op))
    return [ops, args]


def _queue_case(rng):
    ops, args, size = ["MyQueue"], [[]], 0
    for _ in range(rng.randint(1, 14)):
        op = rng.choice(["push", "push", "pop", "peek", "empty"]) if size else rng.choice(["push", "empty"])
        ops.append(op)
        args.append([rng.randint(1, 9)] if op == "push" else [])
        size += 1 if op == "push" else -1 if op == "pop" else 0
    return [ops, args]


def _pings(rng):
    times = sorted(rng.sample(range(1, 9000), rng.randint(1, 10)))
    return [["RecentCounter"] + ["ping"] * len(times), [[]] + [[t] for t in times]]


def _grid(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    return [[[rng.choice((0, 1, 1, 2)) for _ in range(cols)] for _ in range(rows)]]


_WAVE = [(i * 7919) % 10007 - 5000 for i in range(10000)]

SPECS = [
    Spec(
        id="recent-requests", title="Requests in the Last Three Seconds", difficulty="beginner", topic="queue",
        tags=(T, "design", "sliding window"), kind="design", function="RecentCounter", params=(),
        methods=(("ping", ("t",)),),
        statement=(
            "An API gateway counts recent requests. Each `ping(t)` records a request at time t milliseconds (t "
            "always increases) and returns how many requests happened in [t - 3000, t]."
        ),
        constraints=("1 ≤ t ≤ 10^9", "up to 10,000 pings"),
        examples=(ex([["RecentCounter", "ping", "ping", "ping", "ping"], [[], [1], [100], [3001], [3002]]], [None, 1, 2, 3, 3]),),
        tests=(
            [["RecentCounter", "ping"], [[], [5]]],
            [["RecentCounter", "ping", "ping"], [[], [1], [3002]]],
            [["RecentCounter", "ping", "ping", "ping"], [[], [1000], [4000], [4001]]],
            [["RecentCounter"] + ["ping"] * 10000, [[]] + [[i * 7] for i in range(1, 10001)]],
        ),
        solve=RecentCounter, brute=SlowCounter, gen=_pings,
    ),
    Spec(
        id="queue-from-stacks", title="A Queue Built From Two Stacks", difficulty="beginner", topic="queue",
        tags=(T, "stack", "design"), kind="design", function="MyQueue", params=(),
        methods=(("push", ("x",)), ("pop", ()), ("peek", ()), ("empty", ())),
        statement=(
            "Build a first-in-first-out queue using only stacks (push to top, pop from top). `push(x)` adds to the "
            "back, `pop()` removes and returns the front, `peek()` returns the front, `empty()` says whether it is "
            "empty. Each operation should be O(1) on average."
        ),
        constraints=("pop and peek are only called on a non-empty queue", "up to 10,000 calls"),
        examples=(ex([["MyQueue", "push", "push", "peek", "pop", "empty"], [[], [1], [2], [], [], []]], [None, None, None, 1, 1, False]),),
        tests=(
            [["MyQueue", "empty"], [[], []]],
            [["MyQueue", "push", "pop", "empty"], [[], [5], [], []]],
            [["MyQueue", "push", "push", "pop", "push", "peek"], [[], [1], [2], [], [3], []]],
            [["MyQueue"] + ["push"] * 3000 + ["pop"] * 3000, [[]] + [[i] for i in range(3000)] + [[]] * 3000],
        ),
        solve=MyQueue, brute=SlowQueue, gen=_queue_case,
    ),
    Spec(
        id="first-negative-in-window", title="First Negative in Every Window", difficulty="beginner", topic="queue",
        tags=(T, "sliding window"), function="first_negatives", params=("nums", "k"),
        statement="For each window of `k` consecutive values, return its first negative number, or 0 if it has none.",
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000",),
        examples=(ex([[-8, 2, 3, -6, 10], 2], [-8, 0, -6, -6]), ex([[12, -1, -7, 8, -15, 30, 16, 28], 3], [-1, -1, -7, -15, -15, 0])),
        tests=([[5], 1], [[-1], 1], [[1, 2, 3], 3], [_WAVE, 50]),
        solve=first_negatives,
        brute=lambda nums, k: [next((x for x in nums[i:i + k] if x < 0), 0) for i in range(len(nums) - k + 1)],
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 10, -5, 5, n_min=1)),
    ),
    Spec(
        id="ticket-queue-time", title="Time to Buy Tickets", difficulty="beginner", topic="queue",
        tags=(T, "simulation"), function="ticket_time", params=("tickets", "k"),
        statement=(
            "People stand in a queue; person i wants tickets[i] tickets. Each second the person at the front buys "
            "one ticket and, if they want more, goes to the back. Return the seconds until person `k` has all "
            "their tickets."
        ),
        constraints=("1 ≤ len(tickets) ≤ 100", "1 ≤ tickets[i] ≤ 100"),
        examples=(ex([[2, 3, 2], 2], 6), ex([[5, 1, 1, 1], 0], 8)),
        tests=([[1], 0], [[3, 1], 1], [[1, 5, 1], 1], [[(i * 37) % 100 + 1 for i in range(100)], 57]),
        solve=ticket_time, brute=slow_tickets,
        gen=lambda r: (lambda v: [v, r.randrange(len(v))])(ints(r, 6, 1, 5, n_min=1)),
    ),
    Spec(
        id="reverse-first-k", title="Reverse the First K in a Queue", difficulty="beginner", topic="queue",
        tags=(T, "stack"), function="reverse_first_k", params=("queue", "k"),
        statement="Reverse the order of the first `k` elements of the queue, keep the rest in order, and return the queue.",
        constraints=("1 ≤ k ≤ len(queue) ≤ 20,000",),
        examples=(ex([[1, 2, 3, 4, 5], 3], [3, 2, 1, 4, 5]),),
        tests=([[1], 1], [[1, 2], 2], [[4, 3, 2, 1], 1], [list(range(20000)), 12345]),
        solve=reverse_first_k, brute=lambda q, k: q[:k][::-1] + q[k:],
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 10, n_min=1)),
    ),
    Spec(
        id="circular-queue", title="Design a Circular Queue", difficulty="intermediate", topic="queue",
        tags=(T, "design", "arrays"), kind="design", function="MyCircularQueue", params=("k",),
        methods=(("en_queue", ("value",)), ("de_queue", ()), ("front", ()), ("rear", ()), ("is_empty", ()), ("is_full", ())),
        statement=(
            "A ring buffer for a ride-tracking service holds at most `k` values in a fixed-size array. "
            "`en_queue(value)` adds to the back (false if full), `de_queue()` removes the front (false if empty), "
            "`front()` and `rear()` return the front and back values (-1 if empty), and `is_empty()` and "
            "`is_full()` report the state."
        ),
        constraints=("1 ≤ k ≤ 1,000", "0 ≤ value ≤ 1,000", "up to 3,000 calls"),
        examples=(
            ex([["MyCircularQueue", "en_queue", "en_queue", "en_queue", "en_queue", "rear", "is_full", "de_queue", "en_queue", "rear"],
                [[3], [1], [2], [3], [4], [], [], [], [4], []]],
               [None, True, True, True, False, 3, True, True, True, 4]),
        ),
        tests=(
            [["MyCircularQueue", "front", "de_queue"], [[1], [], []]],
            [["MyCircularQueue", "en_queue", "is_full", "rear"], [[1], [7], [], []]],
            [["MyCircularQueue", "en_queue", "de_queue", "en_queue", "front"], [[2], [1], [], [2], []]],
            [["MyCircularQueue"] + ["en_queue", "en_queue", "de_queue", "front", "rear"] * 600,
             [[50]] + [a for i in range(600) for a in ([i % 1000], [(i * 3) % 1000], [], [], [])]],
        ),
        solve=MyCircularQueue, brute=SlowCircular,
        gen=lambda r: _ops(r, "MyCircularQueue", ["en_queue", "de_queue", "front", "rear", "is_empty", "is_full"],
                           lambda op: [r.randint(0, 9)] if op == "en_queue" else [], start=[r.randint(1, 3)]),
    ),
    Spec(
        id="rotting-oranges", title="How Long Until Every Order Spoils", difficulty="intermediate", topic="queue",
        tags=(T, "bfs", "matrix", "graphs"), function="rotting_minutes", params=("grid",),
        statement=(
            "In a warehouse grid, 0 is an empty shelf, 1 a fresh item and 2 a spoiled one. Every minute, fresh items "
            "next to a spoiled one (up, down, left, right) spoil. Return the minutes until no fresh item is left, "
            "or -1 if some never spoil."
        ),
        constraints=("1 ≤ rows, columns ≤ 50",),
        examples=(ex([[[2, 1, 1], [1, 1, 0], [0, 1, 1]]], 4), ex([[[2, 1, 1], [0, 1, 1], [1, 0, 1]]], -1, "The bottom-left item is cut off."),
                  ex([[[0, 2]]], 0)),
        tests=([[[1]]], [[[2]]], [[[2, 1], [1, 1]]], [[[2] + [1] * 49] + [[1] * 50 for _ in range(49)]]),
        solve=rotting_minutes, brute=slow_rotting, gen=_grid,
    ),
    Spec(
        id="senate-vote", title="Which Party Wins the Senate?", difficulty="intermediate", topic="queue",
        tags=(T, "greedy", "simulation"), function="senate_winner", params=("senate",),
        statement=(
            "Senators from two parties, R (Radiant) and D (Dire), act in turn, round after round, in the order of "
            "`senate`. On their turn, a senator still in the game removes the next rival senator (going round in "
            "order). When only one party is left, it wins. Return \"Radiant\" or \"Dire\"."
        ),
        constraints=("1 ≤ len(senate) ≤ 10,000",),
        examples=(ex(["RD"], "Radiant"), ex(["RDD"], "Dire")),
        tests=(["R"], ["DR"], ["DDRRR"], ["RD" * 2500 + "D"]),
        solve=senate_winner, brute=slow_senate, brute_tests=False, gen=lambda r: [word(r, 9, "RD", n_min=1)],
    ),
    Spec(
        id="moving-average", title="Moving Average of the Last N", difficulty="intermediate", topic="queue",
        tags=(T, "design", "sliding window"), kind="design", function="MovingAverage", params=("size",),
        methods=(("next", ("val",)),),
        statement=(
            "A dashboard shows the average delivery time of the last `size` orders. `next(val)` adds a time and "
            "returns the average of the last `size` values (or of all of them, if fewer have arrived)."
        ),
        constraints=("1 ≤ size ≤ 1,000", "up to 10,000 calls"),
        examples=(ex([["MovingAverage", "next", "next", "next", "next"], [[3], [1], [10], [3], [5]]], [None, 1.0, 5.5, 4.666667, 6.0]),),
        tests=(
            [["MovingAverage", "next"], [[1], [4]]],
            [["MovingAverage", "next", "next"], [[1], [4], [8]]],
            [["MovingAverage", "next", "next", "next"], [[2], [-3], [3], [9]]],
            [["MovingAverage"] + ["next"] * 10000, [[100]] + [[v] for v in _WAVE]],
        ),
        solve=MovingAverage, brute=SlowAverage,
        gen=lambda r: [["MovingAverage"] + ["next"] * 8, [[r.randint(1, 4)]] + [[r.randint(-9, 9)] for _ in range(8)]],
    ),
    Spec(
        id="first-unique-in-stream", title="First Unique Character So Far", difficulty="intermediate", topic="queue",
        tags=(T, "hashing", "strings"), function="first_unique_stream", params=("stream",),
        statement=(
            "Characters arrive one by one. After each one, write down the first character so far that has appeared "
            "exactly once, or '#' if there is none. Return what was written, as one string."
        ),
        constraints=("1 ≤ len(stream) ≤ 100,000",),
        examples=(ex(["aabc"], "a#bb"), ex(["zz"], "z#")),
        tests=(["a"], ["ab"], ["abba"], ["".join("abcdefghij"[(i * i) % 10] for i in range(20000))]),
        solve=first_unique_stream, brute=slow_unique_stream, gen=lambda r: [word(r, 9, "abc", n_min=1)],
    ),
    Spec(
        id="shortest-sum-at-least", title="Shortest Run With Sum at Least K", difficulty="advanced", topic="queue",
        tags=(T, "prefix sums", "monotonic queue"), function="shortest_sum_at_least", params=("nums", "k"),
        statement=(
            "Return the length of the shortest non-empty run of consecutive values in `nums` whose sum is at least "
            "`k`, or -1 if there is none. Values can be negative, so a simple sliding window does not work."
        ),
        constraints=("1 ≤ len(nums) ≤ 20,000", "-10^5 ≤ nums[i] ≤ 10^5", "1 ≤ k ≤ 10^9"),
        examples=(ex([[1], 1], 1), ex([[1, 2], 4], -1), ex([[2, -1, 2], 3], 3)),
        tests=([[5], 6], [[-1, 5], 5], [[84, -37, 32, 40, 95], 167], [_WAVE, 60000]),
        solve=shortest_sum_at_least, brute=slow_shortest, gen=lambda r: [ints(r, 9, -5, 8, n_min=1), r.randint(1, 15)],
    ),
    Spec(
        id="constrained-subsequence-sum", title="Best Sum With Gaps of at Most K", difficulty="advanced", topic="queue",
        tags=(T, "dynamic programming", "monotonic queue"), function="constrained_sum", params=("nums", "k"),
        statement=(
            "Choose a non-empty subsequence of `nums` such that any two chosen values next to each other in the "
            "subsequence are at most `k` positions apart in `nums`. Return the largest possible sum."
        ),
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000",),
        examples=(ex([[10, 2, -10, 5, 20], 2], 37), ex([[-1, -2, -3], 1], -1), ex([[10, -2, -10, -5, 20], 2], 23)),
        tests=([[5], 1], [[-5, 5], 1], [[1, -9, -9, 1], 2], [_WAVE, 3]),
        solve=constrained_sum, brute=slow_constrained,
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 10, -9, 9, n_min=1)),
    ),
    Spec(
        id="max-value-of-equation", title="Best Pair of Points Within Reach", difficulty="advanced", topic="queue",
        tags=(T, "monotonic queue", "sliding window"), function="max_equation", params=("points", "k"),
        statement=(
            "`points` are [x, y] pairs sorted by strictly increasing x. Over pairs i < j with x_j - x_i ≤ k, "
            "return the largest value of y_i + y_j + (x_j - x_i). At least one such pair exists."
        ),
        constraints=("2 ≤ len(points) ≤ 20,000", "0 ≤ k ≤ 2 × 10^8"),
        examples=(ex([[[1, 3], [2, 0], [5, 10], [6, -10]], 1], 4), ex([[[0, 0], [3, 0], [9, 2]], 3], 3)),
        tests=([[[1, 1], [2, 2]], 1], [[[1, -5], [2, -5]], 5], [[[1, 0], [4, 9], [5, -9]], 3], [[[i, (i * 37) % 101 - 50] for i in range(20000)], 40]),
        solve=max_equation, brute=slow_equation, gen=_equation_points,
    ),
    Spec(
        id="jump-for-max-score", title="Jump Ahead for the Best Score", difficulty="advanced", topic="queue",
        tags=(T, "dynamic programming", "monotonic queue"), function="jump_score", params=("nums", "k"),
        statement=(
            "Start at index 0 and finish at the last index. From index i you may jump to any of i + 1 to i + k. "
            "Your score is the sum of the values at every index you land on (start and end included). Return the "
            "best score."
        ),
        constraints=("1 ≤ k ≤ len(nums) ≤ 20,000",),
        examples=(ex([[1, -1, -2, 4, -7, 3], 2], 7), ex([[10, -5, -2, 4, 0, 3], 3], 17)),
        tests=([[5], 1], [[1, -9, 1], 1], [[1, -9, 1], 2], [_WAVE, 7]),
        solve=jump_score, brute=slow_jump,
        gen=lambda r: (lambda v: [v, r.randint(1, len(v))])(ints(r, 10, -9, 9, n_min=1)),
    ),
    Spec(
        id="longest-within-limit", title="Longest Run Within a Price Band", difficulty="advanced", topic="queue",
        tags=(T, "sliding window", "monotonic queue"), function="longest_within_limit", params=("nums", "limit"),
        statement=(
            "Return the length of the longest run of consecutive values in which the largest and smallest differ "
            "by at most `limit`. Aim for O(n)."
        ),
        constraints=("1 ≤ len(nums) ≤ 20,000", "0 ≤ limit ≤ 10^9"),
        examples=(ex([[8, 2, 4, 7], 4], 2), ex([[10, 1, 2, 4, 7, 2], 5], 4), ex([[4, 2, 2, 2, 4, 4, 2, 2], 0], 3)),
        tests=([[1], 0], [[1, 5], 3], [[3, 3, 3], 0], [_WAVE, 3000]),
        solve=longest_within_limit, brute=slow_limit, gen=lambda r: [ints(r, 10, 0, 9, n_min=1), r.randint(0, 5)],
    ),
]
