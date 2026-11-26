"""Greedy algorithms. Slow solutions try every choice (exhaustive search or plain dynamic programming)."""

import heapq
import itertools
from functools import lru_cache

from tools.coding_bank.kit import ints, word
from tools.coding_bank.spec import Spec, ex

T = "greedy"


# Beginner


def assign_cookies(greed, sizes):
    greed, sizes = sorted(greed), sorted(sizes)
    child = 0
    for size in sizes:
        if child < len(greed) and size >= greed[child]:
            child += 1
    return child


def slow_cookies(greed, sizes):
    best = 0
    for count in range(1, min(len(greed), len(sizes)) + 1):
        for kids in itertools.combinations(sorted(greed), count):
            for cookies in itertools.combinations(sorted(sizes), count):
                if all(c >= g for g, c in zip(kids, cookies)):
                    best = max(best, count)
    return best


def lemonade_change(bills):
    fives = tens = 0
    for bill in bills:
        if bill == 5:
            fives += 1
        elif bill == 10:
            if not fives:
                return False
            fives, tens = fives - 1, tens + 1
        elif tens and fives:
            tens, fives = tens - 1, fives - 1
        elif fives >= 3:
            fives -= 3
        else:
            return False
    return True


def slow_lemonade(bills):
    """Try every way of giving change and keep every reachable till."""
    tills = {(0, 0)}
    for bill in bills:
        nxt = set()
        for fives, tens in tills:
            if bill == 5:
                nxt.add((fives + 1, tens))
            elif bill == 10 and fives:
                nxt.add((fives - 1, tens + 1))
            elif bill == 20:
                if tens and fives:
                    nxt.add((fives - 1, tens - 1))
                if fives >= 3:
                    nxt.add((fives - 3, tens))
        if not nxt:
            return False
        tills = nxt
    return True


def max_units(box_types, truck_size):
    total = 0
    for boxes, units in sorted(box_types, key=lambda b: -b[1]):
        take = min(boxes, truck_size)
        total, truck_size = total + take * units, truck_size - take
    return total


def slow_units(box_types, truck_size):
    every = sorted((units for boxes, units in box_types for _ in range(boxes)), reverse=True)
    return sum(every[:truck_size])


def can_place_flowers(bed, n):
    bed = [0] + bed + [0]
    for i in range(1, len(bed) - 1):
        if bed[i - 1] == bed[i] == bed[i + 1] == 0:
            bed[i] = 1
            n -= 1
    return n <= 0


def slow_flowers(bed, n):
    empty = [i for i, v in enumerate(bed) if v == 0]
    for chosen in itertools.combinations(empty, n):
        trial = bed[:]
        for i in chosen:
            trial[i] = 1
        if all(not (trial[i] and trial[i + 1]) for i in range(len(trial) - 1)):
            return True
    return n == 0


def seat_moves(seats, students):
    return sum(abs(a - b) for a, b in zip(sorted(seats), sorted(students)))


def slow_seats(seats, students):
    return min(sum(abs(s - p) for s, p in zip(order, students)) for order in itertools.permutations(seats))


# Intermediate


def can_jump(nums):
    reach = 0
    for i, n in enumerate(nums):
        if i > reach:
            return False
        reach = max(reach, i + n)
    return True


def slow_jump(nums):
    seen, stack = {0}, [0]
    while stack:
        i = stack.pop()
        for j in range(i + 1, min(len(nums), i + nums[i] + 1)):
            if j not in seen:
                seen.add(j)
                stack.append(j)
    return len(nums) - 1 in seen


def gas_station(gas, cost):
    if sum(gas) < sum(cost):
        return -1
    start = tank = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:
            start, tank = i + 1, 0
    return start


def slow_gas(gas, cost):
    n = len(gas)
    for start in range(n):
        tank = 0
        for step in range(n):
            i = (start + step) % n
            tank += gas[i] - cost[i]
            if tank < 0:
                break
        else:
            return start
    return -1


def _gas_case(rng):
    n = rng.randint(1, 6)
    return [ints(rng, n, 0, 6, n_min=n), ints(rng, n, 0, 6, n_min=n)]


def partition_labels(s):
    last = {c: i for i, c in enumerate(s)}
    out, start, end = [], 0, 0
    for i, c in enumerate(s):
        end = max(end, last[c])
        if i == end:
            out.append(end - start + 1)
            start = i + 1
    return out


def slow_labels(s):
    """Cut wherever no letter appears on both sides of the cut."""
    cuts = [i for i in range(1, len(s)) if not set(s[:i]) & set(s[i:])]
    edges = [0] + cuts + [len(s)]
    return [b - a for a, b in zip(edges, edges[1:])]


def boats(people, limit):
    people = sorted(people)
    lo, hi, count = 0, len(people) - 1, 0
    while lo <= hi:
        if people[lo] + people[hi] <= limit:
            lo += 1
        hi -= 1
        count += 1
    return count


def slow_boats(people, limit):
    @lru_cache(maxsize=None)
    def best(left):
        if not left:
            return 0
        first, rest = left[0], left[1:]
        options = [1 + best(rest)]
        for i, other in enumerate(rest):
            if first + other <= limit:
                options.append(1 + best(rest[:i] + rest[i + 1:]))
        return min(options)

    return best(tuple(sorted(people)))


def min_jumps(nums):
    jumps = reach = edge = 0
    for i in range(len(nums) - 1):
        reach = max(reach, i + nums[i])
        if i == edge:
            jumps, edge = jumps + 1, reach
    return jumps


def slow_min_jumps(nums):
    best = [0] + [float("inf")] * (len(nums) - 1)
    for i in range(len(nums)):
        for j in range(i + 1, min(len(nums), i + nums[i] + 1)):
            best[j] = min(best[j], best[i] + 1)
    return best[-1]


def _reachable_jumps(rng):
    n = rng.randint(1, 9)
    nums = [rng.randint(1, 3) for _ in range(n)]
    return [nums]


# Advanced


def candy(ratings):
    give = [1] * len(ratings)
    for i in range(1, len(ratings)):
        if ratings[i] > ratings[i - 1]:
            give[i] = give[i - 1] + 1
    for i in range(len(ratings) - 2, -1, -1):
        if ratings[i] > ratings[i + 1]:
            give[i] = max(give[i], give[i + 1] + 1)
    return sum(give)


def slow_candy(ratings):
    give = [1] * len(ratings)
    changed = True
    while changed:
        changed = False
        for i in range(len(ratings)):
            for j in (i - 1, i + 1):
                if 0 <= j < len(ratings) and ratings[i] > ratings[j] and give[i] <= give[j]:
                    give[i], changed = give[j] + 1, True
    return sum(give)


def refuel_stops(target, fuel, stations):
    heap, stops, i = [], 0, 0
    while fuel < target:
        while i < len(stations) and stations[i][0] <= fuel:
            heapq.heappush(heap, -stations[i][1])
            i += 1
        if not heap:
            return -1
        fuel -= heapq.heappop(heap)
        stops += 1
    return stops


def slow_refuel(target, fuel, stations):
    # reach[s]: the farthest distance reachable with s stops (classic O(n^2) dynamic programming).
    reach = [fuel] + [0] * len(stations)
    for i, (where, amount) in enumerate(stations):
        for s in range(i, -1, -1):
            if reach[s] >= where:
                reach[s + 1] = max(reach[s + 1], reach[s] + amount)
    return next((s for s, d in enumerate(reach) if d >= target), -1)


def _stations(rng):
    target = rng.randint(1, 40)
    where = sorted(rng.sample(range(1, target + 1), min(target, rng.randint(0, 5)))) if target > 1 else []
    return [target, rng.randint(1, 15), [[w, rng.randint(1, 15)] for w in where if w < target]]


def min_patches(nums, n):
    reach, patches, i = 0, 0, 0  # Every total in 1..reach can be made.
    while reach < n:
        if i < len(nums) and nums[i] <= reach + 1:
            reach += nums[i]
            i += 1
        else:
            reach += reach + 1
            patches += 1
    return patches


def slow_patches(nums, n):
    def covers(values):
        sums = {0}
        for v in values:
            sums |= {s + v for s in sums}
        return all(t in sums for t in range(1, n + 1))

    for extra in range(0, n + 1):
        for added in itertools.combinations_with_replacement(range(1, n + 1), extra):
            if covers(list(nums) + list(added)):
                return extra
    return -1


def schedule_courses(courses):
    taken, time = [], 0
    for duration, last in sorted(courses, key=lambda c: c[1]):
        heapq.heappush(taken, -duration)
        time += duration
        if time > last:
            time += heapq.heappop(taken)
    return len(taken)


def slow_courses(courses):
    best = 0
    for size in range(1, len(courses) + 1):
        for chosen in itertools.combinations(courses, size):
            time = 0
            if all((time := time + d) <= last for d, last in sorted(chosen, key=lambda c: c[1])):
                best = size
    return best


def remove_k_digits(num, k):
    stack = []
    for digit in num:
        while k and stack and stack[-1] > digit:
            stack.pop()
            k -= 1
        stack.append(digit)
    result = "".join(stack[: len(stack) - k]).lstrip("0")
    return result or "0"


def slow_remove(num, k):
    keep = len(num) - k
    if keep == 0:
        return "0"
    return min(
        ("".join(num[i] for i in idx).lstrip("0") or "0" for idx in itertools.combinations(range(len(num)), keep)),
        key=lambda s: (len(s), s),
    )


_WAVE = [(i * 7919) % 10007 for i in range(10000)]

SPECS = [
    Spec(
        id="assign-cookies", title="Hand Out Snacks to Children", difficulty="beginner", topic="greedy",
        tags=(T, "sorting", "two pointers"), function="assign_cookies", params=("greed", "sizes"),
        statement=(
            "Child i is happy with a snack of size at least greed[i]; each child gets at most one snack and each "
            "snack goes to at most one child. Return the most children you can make happy."
        ),
        constraints=("1 ≤ len(greed) ≤ 10,000", "0 ≤ len(sizes) ≤ 10,000"),
        examples=(ex([[1, 2, 3], [1, 1]], 1), ex([[1, 2], [1, 2, 3]], 2)),
        tests=([[5], []], [[1], [1]], [[3, 1], [2, 2]], [[v % 500 for v in _WAVE], [(v * 3) % 500 for v in _WAVE]]),
        solve=assign_cookies, brute=slow_cookies, gen=lambda r: [ints(r, 5, 1, 6, n_min=1), ints(r, 5, 1, 6)],
    ),
    Spec(
        id="lemonade-change", title="Give Change at a Lemonade Stand", difficulty="beginner", topic="greedy",
        tags=(T, "simulation"), function="lemonade_change", params=("bills",),
        statement=(
            "A drink costs 5. Customers pay with 5, 10 or 20 notes, in order, and you start with no change. "
            "Return true if you can give every customer correct change."
        ),
        constraints=("1 ≤ len(bills) ≤ 10,000", "bills[i] is 5, 10 or 20"),
        examples=(ex([[5, 5, 5, 10, 20]], True), ex([[5, 5, 10, 10, 20]], False)),
        tests=([[5]], [[10]], [[5, 5, 5, 5, 20, 20]], [[(5, 5, 10, 20, 5)[i % 5] for i in range(10000)]]),
        solve=lemonade_change, brute=slow_lemonade, gen=lambda r: [[r.choice((5, 5, 10, 20)) for _ in range(r.randint(1, 10))]],
    ),
    Spec(
        id="load-the-truck", title="Load the Delivery Truck", difficulty="beginner", topic="greedy",
        tags=(T, "sorting"), function="max_units", params=("box_types", "truck_size"),
        statement=(
            "Each [boxes, units] in `box_types` says there are that many boxes holding that many units each. The "
            "truck carries at most `truck_size` boxes. Return the most units it can carry."
        ),
        constraints=("1 ≤ len(box_types) ≤ 1,000", "1 ≤ boxes, units ≤ 1,000", "1 ≤ truck_size ≤ 10^6"),
        examples=(ex([[[1, 3], [2, 2], [3, 1]], 4], 8, "1×3 + 2×2 + 1×1."), ex([[[5, 10], [2, 5], [4, 7], [3, 9]], 10], 91)),
        tests=([[[1, 1]], 5], [[[3, 2]], 2], [[[2, 1], [2, 4]], 3], [[[v % 50 + 1, (v * 3) % 1000 + 1] for v in _WAVE[:1000]], 9000]),
        solve=max_units, brute=slow_units,
        gen=lambda r: [[[r.randint(1, 4), r.randint(1, 9)] for _ in range(r.randint(1, 4))], r.randint(1, 12)],
    ),
    Spec(
        id="plant-flowers", title="Plant Without Neighbours", difficulty="beginner", topic="greedy",
        tags=(T, "arrays"), function="can_place_flowers", params=("bed", "n"),
        statement=(
            "`bed` is a row of plots, 1 for planted and 0 for empty; no two planted plots are next to each other. "
            "Return true if `n` more flowers can be planted without breaking that rule."
        ),
        constraints=("1 ≤ len(bed) ≤ 20,000", "0 ≤ n ≤ len(bed)"),
        examples=(ex([[1, 0, 0, 0, 1], 1], True), ex([[1, 0, 0, 0, 1], 2], False)),
        tests=([[0], 1], [[1], 1], [[0, 0, 1, 0, 0], 2], [[0] * 20000, 10000]),
        solve=can_place_flowers, brute=slow_flowers, brute_tests=False,
        gen=lambda r: (lambda bed: [bed, r.randint(0, 4)])([0 if i % 2 or r.random() < 0.7 else 1 for i in range(r.randint(1, 9))]),
    ),
    Spec(
        id="seat-everyone", title="Fewest Moves to Seat Everyone", difficulty="beginner", topic="greedy",
        tags=(T, "sorting"), function="seat_moves", params=("seats", "students"),
        statement=(
            "There are n seats and n students on a line, at the given positions. Moving a student one step costs 1. "
            "Return the fewest moves so every student sits in a different seat."
        ),
        constraints=("1 ≤ n ≤ 10,000",),
        examples=(ex([[3, 1, 5], [2, 7, 4]], 4), ex([[4, 1, 5, 9], [1, 3, 2, 6]], 7)),
        tests=([[1], [1]], [[1], [9]], [[2, 2], [1, 3]], [_WAVE, _WAVE[::-1]]),
        solve=seat_moves, brute=slow_seats,
        gen=lambda r: (lambda n: [ints(r, n, 0, 9, n_min=n), ints(r, n, 0, 9, n_min=n)])(r.randint(1, 6)),
    ),
    Spec(
        id="jump-game", title="Can You Reach the End?", difficulty="intermediate", topic="greedy",
        tags=(T, "arrays"), function="can_jump", params=("nums",),
        statement="From index i you can jump forward up to nums[i] steps. Starting at index 0, return true if you can reach the last index.",
        constraints=("1 ≤ len(nums) ≤ 20,000", "0 ≤ nums[i] ≤ 10^5"),
        examples=(ex([[2, 3, 1, 1, 4]], True), ex([[3, 2, 1, 0, 4]], False, "Every path stops at index 3.")),
        tests=([[0]], [[0, 1]], [[1, 0, 1]], [[1] * 19999 + [0]]),
        solve=can_jump, brute=slow_jump, gen=lambda r: [ints(r, 9, 0, 3, n_min=1)],
    ),
    Spec(
        id="gas-station", title="Where to Start a Round Trip", difficulty="intermediate", topic="greedy",
        tags=(T, "arrays"), function="gas_station", params=("gas", "cost"),
        statement=(
            "Stations stand on a circular route. Station i gives gas[i] fuel, and driving from it to the next "
            "station uses cost[i]. With an empty tank, return the station where you can start and go all the way "
            "round, or -1. If several stations work, return the smallest index."
        ),
        constraints=("1 ≤ n ≤ 20,000", "0 ≤ gas[i], cost[i] ≤ 10,000"),
        examples=(ex([[1, 2, 3, 4, 5], [3, 4, 5, 1, 2]], 3), ex([[2, 3, 4], [3, 4, 3]], -1)),
        tests=([[5], [4]], [[1], [2]], [[3, 1, 1], [1, 2, 2]], [[v % 10 for v in _WAVE], [(v * 3) % 10 for v in _WAVE]]),
        solve=gas_station, brute=slow_gas, brute_tests=False,
        gen=_gas_case,
    ),
    Spec(
        id="partition-labels", title="Split So Each Letter Stays in One Part", difficulty="intermediate",
        topic="greedy", tags=(T, "strings", "hashing"), function="partition_labels", params=("s",),
        statement=(
            "Split `s` into as many parts as possible so that each letter appears in only one part. Return the "
            "parts' lengths, in order."
        ),
        constraints=("1 ≤ len(s) ≤ 500",),
        examples=(ex(["ababcbacadefegdehijhklij"], [9, 7, 8]), ex(["eccbbbbdec"], [10])),
        tests=(["a"], ["ab"], ["abba"], ["".join(chr(97 + (i // 20) % 26) for i in range(500))]),
        solve=partition_labels, brute=slow_labels, gen=lambda r: [word(r, 10, "abcd", n_min=1)],
    ),
    Spec(
        id="rescue-boats", title="Fewest Boats, Two People Each", difficulty="intermediate", topic="greedy",
        tags=(T, "two pointers", "sorting"), function="boats", params=("people", "limit"),
        statement=(
            "Each boat carries at most two people and at most `limit` total weight. `people` holds their weights "
            "(each at most `limit`). Return the fewest boats to carry everyone."
        ),
        constraints=("1 ≤ len(people) ≤ 20,000", "1 ≤ people[i] ≤ limit ≤ 30,000"),
        examples=(ex([[1, 2], 3], 1), ex([[3, 2, 2, 1], 3], 3), ex([[3, 5, 3, 4], 5], 4)),
        tests=([[5], 5], [[2, 2], 4], [[1, 1, 1], 2], [[v % 300 + 1 for v in _WAVE], 300]),
        solve=boats, brute=slow_boats, gen=lambda r: (lambda lim: [ints(r, 7, 1, lim, n_min=1), lim])(r.randint(1, 8)),
    ),
    Spec(
        id="fewest-jumps", title="Fewest Jumps to the End", difficulty="intermediate", topic="greedy",
        tags=(T, "bfs", "dynamic programming"), function="min_jumps", params=("nums",),
        statement=(
            "From index i you can jump forward up to nums[i] steps. Return the fewest jumps from index 0 to the "
            "last index. The end can always be reached."
        ),
        constraints=("1 ≤ len(nums) ≤ 20,000", "0 ≤ nums[i] ≤ 1,000"),
        examples=(ex([[2, 3, 1, 1, 4]], 2), ex([[2, 3, 0, 1, 4]], 2)),
        tests=([[0]], [[1, 1]], [[3, 0, 0, 1]], [[1] * 20000]),
        solve=min_jumps, brute=slow_min_jumps, gen=_reachable_jumps,
    ),
    Spec(
        id="candy", title="Fewest Treats by Rating", difficulty="advanced", topic="greedy",
        tags=(T, "arrays"), function="candy", params=("ratings",),
        statement=(
            "Children stand in a line with the given ratings. Each gets at least one treat, and a child with a "
            "higher rating than a neighbour gets more treats than that neighbour. Return the fewest treats."
        ),
        constraints=("1 ≤ len(ratings) ≤ 20,000",),
        examples=(ex([[1, 0, 2]], 5), ex([[1, 2, 2]], 4, "1, 2, 1: equal neighbours need not differ.")),
        tests=([[5]], [[1, 2]], [[3, 2, 1]], [[v % 100 for v in _WAVE]]),
        solve=candy, brute=slow_candy, gen=lambda r: [ints(r, 9, 0, 4, n_min=1)],
    ),
    Spec(
        id="refuel-stops", title="Fewest Fuel Stops", difficulty="advanced", topic="greedy",
        tags=(T, "heap", "dynamic programming"), function="refuel_stops", params=("target", "fuel", "stations"),
        statement=(
            "A delivery van must drive `target` km and starts with `fuel` litres, using one litre per km. Each "
            "[position, litres] in `stations` (sorted by position) offers fuel. Return the fewest stops to reach the "
            "target, or -1. Arriving with an empty tank still counts."
        ),
        constraints=("1 ≤ target, fuel ≤ 10^9", "0 ≤ len(stations) ≤ 500"),
        examples=(ex([1, 1, []], 0), ex([100, 1, [[10, 100]]], -1), ex([100, 10, [[10, 60], [20, 30], [30, 30], [60, 40]]], 2)),
        tests=([10, 10, [[5, 5]]], [10, 5, [[5, 5]]], [10, 4, [[5, 5]]], [100000, 1, [[i, (i * 37) % 600 + 1] for i in range(1, 501)]]),
        solve=refuel_stops, brute=slow_refuel, gen=_stations,
    ),
    Spec(
        id="patching-array", title="Fewest Numbers to Add to Make Every Total", difficulty="advanced", topic="greedy",
        tags=(T, "math"), function="min_patches", params=("nums", "n"),
        statement=(
            "`nums` is sorted. Add as few numbers as possible so that every total from 1 to `n` can be made as the "
            "sum of some of the numbers (each used at most once). Return how many you must add."
        ),
        constraints=("1 ≤ len(nums) ≤ 1,000", "1 ≤ nums[i] ≤ 10^4", "1 ≤ n ≤ 2^31 - 1"),
        examples=(ex([[1, 3], 6], 1, "Adding 2 makes 1 to 6."), ex([[1, 5, 10], 20], 2), ex([[1, 2, 2], 5], 0)),
        tests=([[1], 1], [[2], 3], [[1, 1, 1], 8], [[1, 2, 31, 33], 2147483647]),
        solve=min_patches, brute=slow_patches, brute_tests=False, gen=lambda r: [sorted_small(r), r.randint(1, 8)],
    ),
    Spec(
        id="course-schedule-deadlines", title="Most Courses Before Their Deadlines", difficulty="advanced",
        topic="greedy", tags=(T, "heap", "sorting"), function="schedule_courses", params=("courses",),
        statement=(
            "Each [duration, last_day] course takes `duration` days in a row and must finish by `last_day`. You "
            "take one course at a time, starting on day 1. Return the most courses you can finish."
        ),
        constraints=("1 ≤ len(courses) ≤ 10,000", "1 ≤ duration, last_day ≤ 10,000"),
        examples=(ex([[[100, 200], [200, 1300], [1000, 1250], [2000, 3200]]], 3), ex([[[3, 2], [4, 3]]], 0)),
        tests=([[[1, 2]]], [[[2, 1]]], [[[5, 5], [4, 6], [2, 6]]], [[[v % 100 + 1, (v * 3) % 10000 + 1] for v in _WAVE]]),
        solve=schedule_courses, brute=slow_courses,
        gen=lambda r: [[[r.randint(1, 5), r.randint(1, 12)] for _ in range(r.randint(1, 6))]],
    ),
    Spec(
        id="remove-k-digits", title="Remove K Digits for the Smallest Number", difficulty="advanced", topic="greedy",
        tags=(T, "stack", "strings"), function="remove_k_digits", params=("num", "k"),
        statement=(
            "`num` is a non-negative integer as a string. Remove exactly `k` digits so the number left is as small "
            "as possible, and return it as a string without leading zeros (\"0\" if nothing is left)."
        ),
        constraints=("1 ≤ k ≤ len(num) ≤ 100,000", "num has no leading zeros except \"0\""),
        examples=(ex(["1432219", 3], "1219"), ex(["10200", 1], "200"), ex(["10", 2], "0")),
        tests=(["9", 1], ["112", 1], ["1234567890", 9], ["".join(str((i * 7) % 10) for i in range(20000)), 7000]),
        solve=remove_k_digits, brute=slow_remove, brute_tests=False,
        gen=lambda r: (lambda num: [num, r.randint(1, len(num))])(str(r.randint(1, 9)) + word(r, 6, "0123456789")),
    ),
]


def sorted_small(rng):
    return sorted(ints(rng, 3, 1, 5, n_min=1))
