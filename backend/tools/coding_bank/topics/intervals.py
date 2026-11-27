"""Intervals (more of them; the first one is in core.py). Slow solutions mark every point."""

import heapq
from bisect import bisect_left, insort

from tools.coding_bank.kit import ints
from tools.coding_bank.spec import Spec, ex

T = "intervals"


def _covered(intervals):
    """Every integer point covered by closed intervals [a, b]."""
    return {p for a, b in intervals for p in range(a, b + 1)}


def _runs(points):
    """Sorted points grouped into closed runs [a, b]."""
    out = []
    for p in sorted(points):
        if out and p == out[-1][1] + 1:
            out[-1][1] = p
        else:
            out.append([p, p])
    return out


def _intervals(rng, n_max=6, hi=20, n_min=0):
    out = []
    for _ in range(rng.randint(n_min, n_max)):
        a = rng.randint(0, hi)
        out.append([a, a + rng.randint(0, 6)])
    return out


def can_attend(intervals):
    intervals = sorted(intervals)
    return all(a[1] <= b[0] for a, b in zip(intervals, intervals[1:]))


def summary_ranges(nums):
    out, start = [], 0
    for i in range(1, len(nums) + 1):
        if i == len(nums) or nums[i] != nums[i - 1] + 1:
            out.append(str(nums[start]) if start == i - 1 else f"{nums[start]}->{nums[i - 1]}")
            start = i
    return out


def missing_ranges(nums, lower, upper):
    out, prev = [], lower - 1
    for n in nums + [upper + 1]:
        if n - prev >= 2:
            out.append([prev + 1, n - 1])
        prev = n
    return out


def poisoned_time(series, duration):
    total = 0
    for a, b in zip(series, series[1:] + [float("inf")]):
        total += min(duration, b - a)
    return total


def free_days(days, meetings):
    busy, end = 0, 0
    for a, b in sorted(meetings):
        if b > end:
            busy += b - max(a, end + 1) + 1
            end = b
    return days - busy


def insert_interval(intervals, new):
    out, i = [], 0
    while i < len(intervals) and intervals[i][1] < new[0]:
        out.append(intervals[i])
        i += 1
    start, end = new
    while i < len(intervals) and intervals[i][0] <= end:
        start, end = min(start, intervals[i][0]), max(end, intervals[i][1])
        i += 1
    return out + [[start, end]] + intervals[i:]


def _disjoint(rng):
    points = sorted(rng.sample(range(0, 30), 2 * rng.randint(0, 4)))
    return [[points[i], points[i + 1]] for i in range(0, len(points), 2)]


def slow_insert(intervals, new):
    """Merge by repeatedly joining any two overlapping intervals."""
    items = [list(x) for x in intervals] + [list(new)]
    changed = True
    while changed:
        changed = False
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i], items[j]
                if a[0] <= b[1] and b[0] <= a[1]:
                    items[i] = [min(a[0], b[0]), max(a[1], b[1])]
                    items.pop(j)
                    changed = True
                    break
            if changed:
                break
    return sorted(items)


def removals_for_no_overlap(intervals):
    end, kept = float("-inf"), 0
    for a, b in sorted(intervals, key=lambda x: x[1]):
        if a >= end:
            kept, end = kept + 1, b
    return len(intervals) - kept


def slow_removals(intervals):
    import itertools

    for keep in range(len(intervals), -1, -1):
        for chosen in itertools.combinations(sorted(intervals), keep):
            if all(x[1] <= y[0] for x, y in zip(chosen, chosen[1:])):
                return len(intervals) - keep
    return len(intervals)


def _open_intervals(rng):
    out = []
    for _ in range(rng.randint(1, 7)):
        a = rng.randint(0, 15)
        out.append([a, a + rng.randint(1, 5)])
    return [out]


def intersections(first, second):
    out, i, j = [], 0, 0
    while i < len(first) and j < len(second):
        lo, hi = max(first[i][0], second[j][0]), min(first[i][1], second[j][1])
        if lo <= hi:
            out.append([lo, hi])
        if first[i][1] < second[j][1]:
            i += 1
        else:
            j += 1
    return out


def slow_intersections(first, second):
    out = []
    for a in first:
        for b in second:
            lo, hi = max(a[0], b[0]), min(a[1], b[1])
            if lo <= hi:
                out.append([lo, hi])
    return sorted(out)


def min_arrows(points):
    arrows, end = 0, float("-inf")
    for a, b in sorted(points, key=lambda p: p[1]):
        if a > end:
            arrows, end = arrows + 1, b
    return arrows


def slow_arrows(points):
    import itertools

    spots = sorted({p for a, b in points for p in (a, b)})
    for count in range(1, len(points) + 1):
        for chosen in itertools.combinations(spots, count):
            if all(any(a <= x <= b for x in chosen) for a, b in points):
                return count
    return 0


def free_time(schedule):
    events = sorted((a, b) for person in schedule for a, b in person)
    out, end = [], events[0][1]
    for a, b in events[1:]:
        if a > end:
            out.append([end, a])
        end = max(end, b)
    return out


def slow_free_time(schedule):
    """Mark every busy unit of time [t, t + 1), then read off the free runs between the first start and last end."""
    busy = {t for person in schedule for a, b in person for t in range(a, b)}
    lo = min(a for person in schedule for a, _ in person)
    hi = max(b for person in schedule for _, b in person)
    out, t = [], lo
    while t < hi:
        if t in busy:
            t += 1
            continue
        start = t
        while t < hi and t not in busy:
            t += 1
        out.append([start, t])
    return out


def _schedule(rng):
    people = []
    for _ in range(rng.randint(1, 3)):
        points = sorted(rng.sample(range(0, 25), 2 * rng.randint(1, 3)))
        people.append([[points[i], points[i + 1]] for i in range(0, len(points), 2)])
    return [people]


def remove_covered(intervals):
    count, end = 0, -1
    for a, b in sorted(intervals, key=lambda x: (x[0], -x[1])):
        if b > end:
            count, end = count + 1, b
    return count


def slow_covered(intervals):
    return sum(
        not any(j != i and c <= a and b <= d for j, (c, d) in enumerate(intervals))
        for i, (a, b) in enumerate(intervals)
    )


def _distinct_intervals(rng):
    found = set()
    for _ in range(rng.randint(1, 7)):
        a = rng.randint(0, 10)
        found.add((a, a + rng.randint(1, 6)))
    return [[list(x) for x in sorted(found, key=lambda _: rng.random())]]


class SummaryRanges:
    def __init__(self):
        self.starts, self.ends = [], {}  # Sorted starts, and each run's end.

    def add_num(self, value):
        i = bisect_left(self.starts, value)
        if i < len(self.starts) and self.starts[i] == value:
            return
        if i and self.ends[self.starts[i - 1]] >= value:
            return
        left = i and self.ends[self.starts[i - 1]] == value - 1
        right = i < len(self.starts) and self.starts[i] == value + 1
        if left and right:
            start, nxt = self.starts[i - 1], self.starts.pop(i)
            self.ends[start] = self.ends.pop(nxt)
        elif left:
            self.ends[self.starts[i - 1]] = value
        elif right:
            nxt = self.starts[i]
            self.starts[i] = value
            self.ends[value] = self.ends.pop(nxt)
        else:
            insort(self.starts, value)
            self.ends[value] = value

    def get_intervals(self):
        return [[s, self.ends[s]] for s in self.starts]


class SlowSummary:
    def __init__(self):
        self.seen = set()

    def add_num(self, value):
        self.seen.add(value)

    def get_intervals(self):
        return _runs(self.seen)


class MyCalendarTwo:
    def __init__(self):
        self.booked, self.overlaps = [], []

    def book(self, start, end):
        if any(start < b and a < end for a, b in self.overlaps):
            return False
        for a, b in self.booked:
            if start < b and a < end:
                self.overlaps.append((max(a, start), min(b, end)))
        self.booked.append((start, end))
        return True


class SlowCalendar:
    def __init__(self):
        self.count = {}

    def book(self, start, end):
        if any(self.count.get(t, 0) >= 2 for t in range(start, end)):
            return False
        for t in range(start, end):
            self.count[t] = self.count.get(t, 0) + 1
        return True


def smallest_covering(intervals, queries):
    intervals = sorted(intervals)
    heap, i, answer = [], 0, {}
    for q in sorted(set(queries)):
        while i < len(intervals) and intervals[i][0] <= q:
            a, b = intervals[i]
            heapq.heappush(heap, (b - a + 1, b))
            i += 1
        while heap and heap[0][1] < q:
            heapq.heappop(heap)
        answer[q] = heap[0][0] if heap else -1
    return [answer[q] for q in queries]


def _ops(rng, name, op, make):
    ops, args = [name], [[]]
    for _ in range(rng.randint(1, 10)):
        ops.append(op(rng))
        args.append(make(rng, ops[-1]))
    return [ops, args]


SPECS = [
    Spec(
        id="attend-all-meetings", title="Can One Person Attend Every Meeting?", difficulty="beginner", topic="intervals",
        tags=(T, "sorting"), function="can_attend", params=("intervals",),
        statement="Each [start, end] is a meeting (a meeting ending at t does not clash with one starting at t). Return true if none of them overlap.",
        constraints=("0 ≤ len(intervals) ≤ 10,000",),
        examples=(ex([[[0, 30], [5, 10], [15, 20]]], False), ex([[[7, 10], [2, 4]]], True)),
        tests=([[]], [[[1, 2]]], [[[1, 2], [2, 3]]], [[[i * 10, i * 10 + 10] for i in range(10000)]]),
        solve=can_attend,
        brute=lambda iv: all(not (a[0] < b[1] and b[0] < a[1]) for i, a in enumerate(iv) for b in iv[i + 1:]),
        gen=lambda r: [[(lambda a: [a, a + r.randint(1, 5)])(r.randint(0, 20)) for _ in range(r.randint(0, 5))]],
    ),
    Spec(
        id="summary-ranges", title="Summarise a Sorted List as Ranges", difficulty="beginner", topic="intervals",
        tags=(T, "arrays"), function="summary_ranges", params=("nums",),
        statement="`nums` is sorted with distinct values. Return its runs of consecutive numbers as \"a->b\", or \"a\" for a run of one.",
        constraints=("0 ≤ len(nums) ≤ 20,000",),
        examples=(ex([[0, 1, 2, 4, 5, 7]], ["0->2", "4->5", "7"]), ex([[0, 2, 3, 4, 6, 8, 9]], ["0", "2->4", "6", "8->9"])),
        tests=([[]], [[-1]], [[1, 3]], [[i for i in range(30000) if i % 3]]),
        solve=summary_ranges, brute=lambda nums: [str(a) if a == b else f"{a}->{b}" for a, b in _runs(nums)],
        gen=lambda r: [sorted(r.sample(range(-5, 15), r.randint(0, 9)))],
    ),
    Spec(
        id="missing-ranges", title="Ranges Missing From a List", difficulty="beginner", topic="intervals",
        tags=(T, "arrays"), function="missing_ranges", params=("nums", "lower", "upper"),
        statement="`nums` is sorted with distinct values, all between `lower` and `upper`. Return, as [a, b] ranges, every number in [lower, upper] that is not in `nums`.",
        constraints=("0 ≤ len(nums) ≤ 20,000", "-10^9 ≤ lower ≤ upper ≤ 10^9"),
        examples=(ex([[0, 1, 3, 50, 75], 0, 99], [[2, 2], [4, 49], [51, 74], [76, 99]]), ex([[-1], -1, -1], [])),
        tests=([[], 1, 1], [[], -3, 3], [[5], 1, 9], [list(range(0, 20000, 4)), 0, 19999]),
        solve=missing_ranges, brute=lambda nums, lo, hi: _runs(set(range(lo, hi + 1)) - set(nums)),
        gen=lambda r: (lambda lo, hi: [sorted(r.sample(range(lo, hi + 1), r.randint(0, hi - lo + 1))), lo, hi])(*sorted((r.randint(-5, 10), r.randint(-5, 10)))),
    ),
    Spec(
        id="poison-duration", title="Total Time Under an Effect", difficulty="beginner", topic="intervals",
        tags=(T, "simulation"), function="poisoned_time", params=("series", "duration"),
        statement=(
            "At each time in `series` (increasing), an effect starts that lasts `duration` seconds, covering "
            "[t, t + duration - 1]; a new start resets the timer. Return the total seconds the effect is active."
        ),
        constraints=("1 ≤ len(series) ≤ 10,000", "0 ≤ duration ≤ 10^7"),
        examples=(ex([[1, 4], 2], 4), ex([[1, 2], 2], 3)),
        tests=([[5], 0], [[5], 3], [[1, 2, 3], 5], [[i * 3 for i in range(10000)], 4]),
        solve=poisoned_time, brute=lambda s, d: len({t for a in s for t in range(a, a + d)}),
        gen=lambda r: [sorted(r.sample(range(0, 20), r.randint(1, 6))), r.randint(0, 5)],
    ),
    Spec(
        id="days-without-meetings", title="Days With No Meetings", difficulty="beginner", topic="intervals",
        tags=(T, "sorting", "merging"), function="free_days", params=("days", "meetings"),
        statement="An employee works days 1 to `days`. Each [start, end] meeting covers those days, inclusive (meetings may overlap). Return how many days have no meeting.",
        constraints=("1 ≤ days ≤ 10^9", "1 ≤ len(meetings) ≤ 10,000"),
        examples=(ex([10, [[5, 7], [1, 3], [9, 10]]], 2), ex([5, [[2, 4], [1, 3]]], 1), ex([6, [[1, 6]]], 0)),
        tests=([1, [[1, 1]]], [3, [[2, 2]]], [5, [[1, 2], [4, 5]]], [10**9, [[i * 1000 + 1, i * 1000 + 600] for i in range(10000)]]),
        solve=free_days, brute=lambda days, ms: days - len(_covered(ms)),
        gen=lambda r: (lambda d: [d, [(lambda a: [a, min(d, a + r.randint(0, 4))])(r.randint(1, d)) for _ in range(r.randint(1, 4))]])(r.randint(1, 15)),
    ),
    Spec(
        id="insert-interval", title="Insert a Meeting Into a Schedule", difficulty="intermediate", topic="intervals",
        tags=(T, "merging"), function="insert_interval", params=("intervals", "new"),
        statement="`intervals` are sorted and do not overlap. Insert `new`, merging any that overlap (touching ends count as overlapping), and return the sorted result.",
        constraints=("0 ≤ len(intervals) ≤ 10,000",),
        examples=(ex([[[1, 3], [6, 9]], [2, 5]], [[1, 5], [6, 9]]), ex([[[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]], [[1, 2], [3, 10], [12, 16]])),
        tests=([[], [5, 7]], [[[1, 5]], [6, 8]], [[[1, 5]], [0, 0]], [[[i * 10, i * 10 + 5] for i in range(10000)], [12345, 67890]]),
        solve=insert_interval, brute=slow_insert,
        gen=lambda r: [_disjoint(r), (lambda a: [a, a + r.randint(0, 8)])(r.randint(0, 30))],
    ),
    Spec(
        id="fewest-removals-no-overlap", title="Fewest Meetings to Cancel", difficulty="intermediate", topic="intervals",
        tags=(T, "greedy", "sorting"), function="removals_for_no_overlap", params=("intervals",),
        statement="Return the fewest intervals to remove so the rest do not overlap (an interval ending at t does not clash with one starting at t).",
        constraints=("1 ≤ len(intervals) ≤ 20,000",),
        examples=(ex([[[1, 2], [2, 3], [3, 4], [1, 3]]], 1), ex([[[1, 2], [1, 2], [1, 2]]], 2), ex([[[1, 2], [2, 3]]], 0)),
        tests=([[[1, 5]]], [[[1, 5], [2, 3]]], [[[0, 2], [1, 3], [2, 4], [3, 5]]], [[[(i * 37) % 10000, (i * 37) % 10000 + 50] for i in range(20000)]]),
        solve=removals_for_no_overlap, brute=slow_removals, brute_tests=False, gen=_open_intervals,
    ),
    Spec(
        id="interval-intersections", title="Times Both People Are Free", difficulty="intermediate", topic="intervals",
        tags=(T, "two pointers"), function="intersections", params=("first", "second"),
        statement="Each list holds closed intervals, sorted and not overlapping within the list. Return their intersections, sorted.",
        constraints=("0 ≤ len(first), len(second) ≤ 10,000",),
        examples=(ex([[[0, 2], [5, 10], [13, 23], [24, 25]], [[1, 5], [8, 12], [15, 24], [25, 26]]], [[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]]),
                  ex([[[1, 3], [5, 9]], []], [])),
        tests=([[[1, 7]], [[3, 10]]], [[[1, 2]], [[3, 4]]], [[[0, 5]], [[1, 1], [3, 3]]], [[[i * 10, i * 10 + 6] for i in range(4000)], [[i * 7, i * 7 + 2] for i in range(4000)]]),
        solve=intersections, brute=slow_intersections, gen=lambda r: [_disjoint(r), _disjoint(r)],
    ),
    Spec(
        id="min-arrows", title="Fewest Arrows to Burst Every Balloon", difficulty="intermediate", topic="intervals",
        tags=(T, "greedy", "sorting"), function="min_arrows", params=("points",),
        statement="Each [start, end] balloon spans those x positions. A vertical arrow at x bursts every balloon with start ≤ x ≤ end. Return the fewest arrows to burst them all.",
        constraints=("1 ≤ len(points) ≤ 20,000", "-2^31 ≤ start ≤ end ≤ 2^31 - 1"),
        examples=(ex([[[10, 16], [2, 8], [1, 6], [7, 12]]], 2), ex([[[1, 2], [3, 4], [5, 6], [7, 8]]], 4), ex([[[1, 2], [2, 3], [3, 4], [4, 5]]], 2)),
        tests=([[[1, 1]]], [[[1, 5], [2, 2]]], [[[-5, -1], [0, 4]]], [[[(i * 37) % 10000, (i * 37) % 10000 + 30] for i in range(20000)]]),
        solve=min_arrows, brute=slow_arrows, brute_tests=False, gen=lambda r: [_intervals(r, 5, 15, n_min=1)],
    ),
    Spec(
        id="employee-free-time", title="Times When Everyone Is Free", difficulty="advanced", topic="intervals",
        tags=(T, "heap", "merging"), function="free_time", params=("schedule",),
        statement=(
            "schedule[i] lists person i's busy [start, end) blocks, sorted and not overlapping. Return the finite "
            "periods, sorted, when everybody is free (between the first busy start and the last busy end), as [start, end) blocks of positive length."
        ),
        constraints=("1 ≤ people ≤ 50", "1 ≤ blocks per person ≤ 50", "0 ≤ start < end ≤ 10^8"),
        examples=(ex([[[[1, 2], [5, 6]], [[1, 3]], [[4, 10]]]], [[3, 4]]), ex([[[[1, 3], [6, 7]], [[2, 4]], [[2, 5], [9, 12]]]], [[5, 6], [7, 9]])),
        tests=([[[[1, 2]]]], [[[[1, 2]], [[3, 4]]]], [[[[1, 5]], [[2, 3]]]], [[[[p * 7 + i * 400, p * 7 + i * 400 + 100] for i in range(50)] for p in range(50)]]),
        solve=free_time, brute=slow_free_time, gen=_schedule,
    ),
    Spec(
        id="remove-covered-intervals", title="Drop Intervals Covered by Others", difficulty="advanced", topic="intervals",
        tags=(T, "sorting", "greedy"), function="remove_covered", params=("intervals",),
        statement="`intervals` are distinct [a, b). Remove every interval that lies inside another (c ≤ a and b ≤ d). Return how many are left.",
        constraints=("1 ≤ len(intervals) ≤ 20,000", "intervals are distinct"),
        examples=(ex([[[1, 4], [3, 6], [2, 8]]], 2), ex([[[1, 4], [2, 3]]], 1)),
        tests=([[[0, 1]]], [[[1, 2], [1, 4]]], [[[3, 10], [4, 10], [5, 11]]], [[[i, 20000 - (i * 7) % 9000] for i in range(10000)]]),
        solve=remove_covered, brute=slow_covered, brute_tests=False, gen=_distinct_intervals,
    ),
    Spec(
        id="stream-to-intervals", title="Keep a Stream as Disjoint Ranges", difficulty="advanced", topic="intervals",
        tags=(T, "design", "binary search"), kind="design", function="SummaryRanges", params=(),
        methods=(("add_num", ("value",)), ("get_intervals", ())),
        statement=(
            "Order IDs arrive one by one, possibly repeated. `add_num(value)` records one; `get_intervals()` returns "
            "every ID seen so far as sorted, disjoint [start, end] runs of consecutive numbers."
        ),
        constraints=("0 ≤ value ≤ 10^4", "up to 30,000 calls"),
        examples=(
            ex([["SummaryRanges", "add_num", "get_intervals", "add_num", "get_intervals", "add_num", "get_intervals", "add_num", "get_intervals"],
                [[], [1], [], [3], [], [7], [], [2], []]],
               [None, None, [[1, 1]], None, [[1, 1], [3, 3]], None, [[1, 1], [3, 3], [7, 7]], None, [[1, 3], [7, 7]]]),
        ),
        tests=(
            [["SummaryRanges", "get_intervals"], [[], []]],
            [["SummaryRanges", "add_num", "add_num", "get_intervals"], [[], [5], [5], []]],
            [["SummaryRanges", "add_num", "add_num", "add_num", "get_intervals"], [[], [2], [0], [1], []]],
            [["SummaryRanges"] + ["add_num"] * 9000 + ["get_intervals"], [[]] + [[(i * 7) % 10001] for i in range(9000)] + [[]]],
        ),
        solve=SummaryRanges, brute=SlowSummary,
        gen=lambda r: _ops(r, "SummaryRanges", lambda g: g.choice(["add_num", "add_num", "get_intervals"]),
                           lambda g, op: [g.randint(0, 9)] if op == "add_num" else []),
    ),
    Spec(
        id="calendar-no-triple-booking", title="Calendar Without Triple Bookings", difficulty="advanced", topic="intervals",
        tags=(T, "design"), kind="design", function="MyCalendarTwo", params=(), methods=(("book", ("start", "end")),),
        statement=(
            "A meeting room may be double-booked but never triple-booked. `book(start, end)` books [start, end) and "
            "returns true, unless that would make some moment triple-booked, in which case it returns false and books nothing."
        ),
        constraints=("0 ≤ start < end ≤ 10^9", "up to 1,000 calls"),
        examples=(
            ex([["MyCalendarTwo", "book", "book", "book", "book", "book", "book"],
                [[], [10, 20], [50, 60], [10, 40], [5, 15], [5, 10], [25, 55]]],
               [None, True, True, True, False, True, True]),
        ),
        tests=(
            [["MyCalendarTwo", "book"], [[], [1, 2]]],
            [["MyCalendarTwo", "book", "book", "book"], [[], [1, 5], [1, 5], [4, 6]]],
            [["MyCalendarTwo", "book", "book", "book"], [[], [1, 5], [1, 5], [5, 6]]],
            [["MyCalendarTwo"] + ["book"] * 1000, [[]] + [[(i * 37) % 5000, (i * 37) % 5000 + 40] for i in range(1000)]],
        ),
        solve=MyCalendarTwo, brute=SlowCalendar, brute_tests=False,
        gen=lambda r: _ops(r, "MyCalendarTwo", lambda g: "book", lambda g, op: (lambda a: [a, a + g.randint(1, 6)])(g.randint(0, 15))),
    ),
    Spec(
        id="smallest-interval-per-query", title="Smallest Interval Containing Each Query", difficulty="advanced",
        topic="intervals", tags=(T, "heap", "sorting"), function="smallest_covering", params=("intervals", "queries"),
        statement=(
            "For each query q, return the size (b - a + 1) of the smallest closed interval [a, b] in `intervals` that "
            "contains q, or -1 if none does. Aim for O((n + q) log n)."
        ),
        constraints=("1 ≤ len(intervals), len(queries) ≤ 20,000", "1 ≤ a ≤ b ≤ 10^7"),
        examples=(ex([[[1, 4], [2, 4], [3, 6], [4, 4]], [2, 3, 4, 5]], [3, 3, 1, 4]), ex([[[2, 3], [2, 5], [1, 8], [20, 25]], [2, 19, 5, 22]], [2, -1, 4, 6])),
        tests=([[[1, 1]], [1, 2]], [[[1, 10], [5, 6]], [5, 7, 11]], [[[3, 3]], [3, 3]], [[[i, i + (i * 37) % 500] for i in range(1, 8001)], [(i * 7) % 8600 + 1 for i in range(8000)]]),
        solve=smallest_covering,
        brute=lambda iv, qs: [min((b - a + 1 for a, b in iv if a <= q <= b), default=-1) for q in qs],
        gen=lambda r: [[(lambda a: [a, a + r.randint(0, 5)])(r.randint(1, 15)) for _ in range(r.randint(1, 5))], ints(r, 5, 1, 20, n_min=1)],
    ),
]
