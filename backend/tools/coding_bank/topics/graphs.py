"""Graphs (more of them; the first ones are in core.py): BFS, DFS, union-find, topological order, MST."""

import heapq
import itertools
from collections import defaultdict, deque

from tools.coding_bank.kit import ints
from tools.coding_bank.spec import Spec, ex

T = "graphs"


def _edges(rng, n, extra=0.3, directed=False):
    pairs = [(a, b) for a in range(n) for b in range(n) if a != b and (directed or a < b)]
    return [list(p) for p in pairs if rng.random() < extra]


def path_exists(n, edges, source, destination):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        parent[find(a)] = find(b)
    return find(source) == find(destination)


def slow_path(n, edges, source, destination):
    reach, changed = {source}, True
    while changed:
        changed = False
        for a, b in edges:
            if (a in reach) != (b in reach):
                reach |= {a, b}
                changed = True
    return destination in reach


def star_center(edges):
    a, b = edges[0]
    return a if a in edges[1] else b


def _star(rng):
    n = rng.randint(3, 8)
    center = rng.randint(1, n)
    edges = [[center, v] if rng.random() < 0.5 else [v, center] for v in range(1, n + 1) if v != center]
    rng.shuffle(edges)
    return [edges]


def town_judge(n, trust):
    score = [0] * (n + 1)
    for a, b in trust:
        score[a] -= 1
        score[b] += 1
    return next((i for i in range(1, n + 1) if score[i] == n - 1), -1)


def slow_judge(n, trust):
    pairs = {tuple(t) for t in trust}
    for j in range(1, n + 1):
        if all((j, x) not in pairs for x in range(1, n + 1)) and all((x, j) in pairs for x in range(1, n + 1) if x != j):
            return j
    return -1


def _trust(rng):
    n = rng.randint(1, 5)
    trust = [[a, b] for a in range(1, n + 1) for b in range(1, n + 1) if a != b and rng.random() < 0.4]
    if rng.random() < 0.5 and n > 1:
        judge = rng.randint(1, n)
        trust = [t for t in trust if t[0] != judge] + [[a, judge] for a in range(1, n + 1) if a != judge]
        trust = [list(t) for t in dict.fromkeys(map(tuple, trust))]
    return [n, trust]


def flood_fill(image, sr, sc, color):
    image = [row[:] for row in image]
    start = image[sr][sc]
    if start == color:
        return image
    stack = [(sr, sc)]
    while stack:
        r, c = stack.pop()
        if 0 <= r < len(image) and 0 <= c < len(image[0]) and image[r][c] == start:
            image[r][c] = color
            stack += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
    return image


def slow_fill(image, sr, sc, color):
    image = [row[:] for row in image]
    start, region = image[sr][sc], {(sr, sc)}
    changed = True
    while changed:
        changed = False
        for r in range(len(image)):
            for c in range(len(image[0])):
                if (r, c) not in region and image[r][c] == start and any(
                    (r + dr, c + dc) in region for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
                ):
                    region.add((r, c))
                    changed = True
    for r, c in region:
        image[r][c] = color
    return image


def _image(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    image = [[rng.randint(0, 2) for _ in range(cols)] for _ in range(rows)]
    return [image, rng.randrange(rows), rng.randrange(cols), rng.randint(0, 2)]


def provinces(is_connected):
    n, seen, count = len(is_connected), set(), 0
    for start in range(n):
        if start in seen:
            continue
        count += 1
        stack = [start]
        while stack:
            city = stack.pop()
            if city not in seen:
                seen.add(city)
                stack += [j for j in range(n) if is_connected[city][j] and j not in seen]
    return count


def _adjacency(rng):
    n = rng.randint(1, 6)
    m = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    for a, b in _edges(rng, n):
        m[a][b] = m[b][a] = 1
    return [m]


def course_order(n, prerequisites):
    needs, unlocks = [0] * n, defaultdict(list)
    for course, before in prerequisites:
        needs[course] += 1
        unlocks[before].append(course)
    ready = [c for c in range(n) if needs[c] == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        c = heapq.heappop(ready)
        order.append(c)
        for nxt in unlocks[c]:
            needs[nxt] -= 1
            if needs[nxt] == 0:
                heapq.heappush(ready, nxt)
    return order if len(order) == n else []


def slow_order(n, prerequisites):
    """Repeatedly take the smallest course whose prerequisites are all done."""
    done, order = set(), []
    while len(order) < n:
        options = [c for c in range(n) if c not in done and all(b in done for a, b in prerequisites if a == c)]
        if not options:
            return []
        done.add(min(options))
        order.append(min(options))
    return order


def _prereqs(rng):
    n = rng.randint(1, 6)
    return [n, [list(e) for e in {(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 6))} if e[0] != e[1]]]


def count_components(n, edges):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    count = n
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            count -= 1
    return count


def slow_components(n, edges):
    return len({frozenset(_reach(n, edges, v)) for v in range(n)})


def _reach(n, edges, start):
    reach, changed = {start}, True
    while changed:
        changed = False
        for a, b in edges:
            if (a in reach) != (b in reach):
                reach |= {a, b}
                changed = True
    return reach


def redundant_connection(edges):
    parent = list(range(len(edges) + 1))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            return [a, b]
        parent[ra] = rb
    return []


def slow_redundant(edges):
    n = len(edges)
    for i in range(n - 1, -1, -1):
        rest = [[a - 1, b - 1] for j, (a, b) in enumerate(edges) if j != i]
        if count_components(n, rest) == 1:
            return edges[i]
    return []


def _tree_plus_edge(rng):
    n = rng.randint(3, 8)
    edges = [[rng.randint(1, i - 1), i] for i in range(2, n + 1)]
    while True:
        a, b = sorted(rng.sample(range(1, n + 1), 2))
        if [a, b] not in edges and [b, a] not in edges:
            break
    edges.insert(rng.randint(0, len(edges)), [a, b])
    return [[sorted(e) for e in edges]]


def ladder_length(begin, end, words):
    words = set(words)
    if end not in words:
        return 0
    queue, seen = deque([(begin, 1)]), {begin}
    while queue:
        w, steps = queue.popleft()
        if w == end:
            return steps
        for i in range(len(w)):
            for c in "abcdefghijklmnopqrstuvwxyz":
                nxt = w[:i] + c + w[i + 1:]
                if nxt in words and nxt not in seen:
                    seen.add(nxt)
                    queue.append((nxt, steps + 1))
    return 0


def slow_ladder(begin, end, words):
    nodes = list(dict.fromkeys([begin, *words]))
    near = lambda a, b: sum(x != y for x, y in zip(a, b)) == 1  # noqa: E731
    dist = {begin: 1}
    for _ in range(len(nodes)):
        for a in list(dist):
            for b in nodes:
                if b not in dist and near(a, b):
                    dist[b] = dist[a] + 1
    return dist.get(end, 0) if end in words else 0


def _ladder(rng):
    vocab = ["".join(rng.choice("abc") for _ in range(3)) for _ in range(rng.randint(1, 10))]
    return ["".join(rng.choice("abc") for _ in range(3)), rng.choice(vocab), vocab]


def cheapest_flight(n, flights, src, dst, k):
    best = [float("inf")] * n
    best[src] = 0
    for _ in range(k + 1):
        nxt = best[:]
        for a, b, price in flights:
            if best[a] + price < nxt[b]:
                nxt[b] = best[a] + price
        best = nxt
    return -1 if best[dst] == float("inf") else best[dst]


def slow_flight(n, flights, src, dst, k):
    out = defaultdict(list)
    for a, b, p in flights:
        out[a].append((b, p))
    best = float("inf")

    def go(city, cost, stops, visited):
        nonlocal best
        if city == dst:
            best = min(best, cost)
            return
        if stops > k:
            return
        for b, p in out[city]:
            if b not in visited:
                go(b, cost + p, stops + 1, visited | {b})

    go(src, 0, 0, {src})
    return -1 if best == float("inf") else best


def _flights(rng):
    n = rng.randint(2, 5)
    flights = [[a, b, rng.randint(1, 20)] for a, b in _edges(rng, n, 0.45, directed=True)]
    src, dst = rng.sample(range(n), 2)
    return [n, flights, src, dst, rng.randint(0, n - 1)]


def connect_points(points):
    n = len(points)
    in_tree, best, total = [False] * n, [float("inf")] * n, 0
    best[0] = 0
    for _ in range(n):
        i = min((j for j in range(n) if not in_tree[j]), key=lambda j: best[j])
        in_tree[i], total = True, total + best[i]
        for j in range(n):
            if not in_tree[j]:
                d = abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1])
                best[j] = min(best[j], d)
    return total


def slow_connect(points):
    """Kruskal: join the cheapest pairs of groups first."""
    pairs = sorted(
        (abs(a[0] - b[0]) + abs(a[1] - b[1]), i, j)
        for (i, a), (j, b) in itertools.combinations(enumerate(points), 2)
    )
    group = list(range(len(points)))
    total = 0
    for d, i, j in pairs:
        gi, gj = group[i], group[j]
        if gi != gj:
            total += d
            group = [gi if g == gj else g for g in group]
    return total


_RING = [[i, (i + 1) % 2000] for i in range(2000)]

SPECS = [
    Spec(
        id="path-exists", title="Is There a Route Between Two Stops?", difficulty="beginner", topic="graphs",
        tags=(T, "union find", "bfs"), function="path_exists", params=("n", "edges", "source", "destination"),
        statement="Stops are numbered 0 to n - 1 and each [a, b] in `edges` is a two-way road. Return true if `destination` can be reached from `source`.",
        constraints=("1 ≤ n ≤ 20,000", "0 ≤ len(edges) ≤ 20,000"),
        examples=(ex([3, [[0, 1], [1, 2], [2, 0]], 0, 2], True), ex([6, [[0, 1], [0, 2], [3, 5], [5, 4], [4, 3]], 0, 5], False)),
        tests=([1, [], 0, 0], [2, [], 0, 1], [3, [[1, 2]], 2, 1], [20000, [[i, i + 1] for i in range(19998)], 0, 19998]),
        solve=path_exists, brute=slow_path,
        gen=lambda r: (lambda n: [n, _edges(r, n), r.randrange(n), r.randrange(n)])(r.randint(1, 6)),
    ),
    Spec(
        id="star-center", title="Centre of a Star Network", difficulty="beginner", topic="graphs",
        tags=(T,), function="star_center", params=("edges",),
        statement="A network of n nodes (numbered 1 to n) is a star: one centre node joined to every other node, and no other links. Return the centre.",
        constraints=("3 ≤ n ≤ 20,000",),
        examples=(ex([[[1, 2], [2, 3], [4, 2]]], 2), ex([[[1, 2], [5, 1], [1, 3], [1, 4]]], 1)),
        tests=([[[1, 3], [2, 3]]], [[[3, 1], [1, 2]]], [[[4, 2], [2, 1], [3, 2]]], [[[7777, v] for v in range(1, 20001) if v != 7777]]),
        solve=star_center, brute=lambda edges: next(v for v in edges[0] if all(v in e for e in edges)), gen=_star,
    ),
    Spec(
        id="town-judge", title="Find the Town Judge", difficulty="beginner", topic="graphs",
        tags=(T, "counting"), function="town_judge", params=("n", "trust"),
        statement=(
            "People are numbered 1 to n; [a, b] in `trust` means a trusts b. The judge trusts nobody and is trusted by "
            "everyone else. Return the judge's number, or -1 if there is no judge."
        ),
        constraints=("1 ≤ n ≤ 1,000", "trust pairs are distinct"),
        examples=(ex([2, [[1, 2]]], 2), ex([3, [[1, 3], [2, 3], [3, 1]]], -1)),
        tests=([1, []], [2, []], [3, [[1, 3], [2, 3]]], [1000, [[a, 500] for a in range(1, 1001) if a != 500]]),
        solve=town_judge, brute=slow_judge, brute_tests=False, gen=_trust,
    ),
    Spec(
        id="flood-fill", title="Repaint a Region", difficulty="beginner", topic="graphs",
        tags=(T, "dfs", "matrix"), function="flood_fill", params=("image", "sr", "sc", "color"),
        statement=(
            "Starting from pixel (sr, sc), repaint it and every pixel connected to it (up, down, left, right) that has "
            "the same original colour with `color`. Return the new image."
        ),
        constraints=("1 ≤ rows, columns ≤ 50",),
        examples=(ex([[[1, 1, 1], [1, 1, 0], [1, 0, 1]], 1, 1, 2], [[2, 2, 2], [2, 2, 0], [2, 0, 1]]), ex([[[0, 0, 0], [0, 0, 0]], 0, 0, 0], [[0, 0, 0], [0, 0, 0]])),
        tests=([[[5]], 0, 0, 7], [[[1, 2]], 0, 1, 1], [[[1, 0], [0, 1]], 0, 0, 3], [[[(r * c) % 2 for c in range(50)] for r in range(50)], 0, 0, 9]),
        solve=flood_fill, brute=slow_fill, gen=_image,
    ),
    Spec(
        id="count-provinces", title="Count Groups of Connected Cities", difficulty="beginner", topic="graphs",
        tags=(T, "dfs", "union find"), function="provinces", params=("is_connected",),
        statement="is_connected[i][j] is 1 when cities i and j are directly linked (the grid is symmetric). Return how many separate groups of linked cities there are.",
        constraints=("1 ≤ n ≤ 200",),
        examples=(ex([[[1, 1, 0], [1, 1, 0], [0, 0, 1]]], 2), ex([[[1, 0, 0], [0, 1, 0], [0, 0, 1]]], 3)),
        tests=([[[1]]], [[[1, 1], [1, 1]]], [[[1, 0, 1], [0, 1, 0], [1, 0, 1]]], [[[1 if abs(i - j) <= 1 or (i + j) % 50 == 0 else 0 for j in range(200)] for i in range(200)]]),
        solve=provinces,
        brute=lambda m: count_components(len(m), [[i, j] for i in range(len(m)) for j in range(len(m)) if m[i][j]]),
        gen=_adjacency,
    ),
    Spec(
        id="course-order", title="An Order to Take Every Course", difficulty="intermediate", topic="graphs",
        tags=(T, "topological sort", "heap"), function="course_order", params=("n", "prerequisites"),
        statement=(
            "Courses are numbered 0 to n - 1; [a, b] means b must be taken before a. Return an order to take them all: "
            "whenever several courses are available, take the smallest-numbered first. Return [] if it is impossible."
        ),
        constraints=("1 ≤ n ≤ 2,000", "0 ≤ len(prerequisites) ≤ 5,000"),
        examples=(ex([2, [[1, 0]]], [0, 1]), ex([4, [[1, 0], [2, 0], [3, 1], [3, 2]]], [0, 1, 2, 3]), ex([2, [[1, 0], [0, 1]]], [])),
        tests=([1, []], [3, [[0, 2]]], [3, [[0, 1], [1, 2], [2, 0]]], [2000, [[i, i + 1] for i in range(1999)]]),
        solve=course_order, brute=slow_order, brute_tests=False, gen=_prereqs,
    ),
    Spec(
        id="count-components", title="Count Connected Pieces", difficulty="intermediate", topic="graphs",
        tags=(T, "union find"), function="count_components", params=("n", "edges"),
        statement="Nodes are numbered 0 to n - 1 and `edges` are two-way links. Return how many connected pieces the graph has.",
        constraints=("1 ≤ n ≤ 20,000", "0 ≤ len(edges) ≤ 20,000"),
        examples=(ex([5, [[0, 1], [1, 2], [3, 4]]], 2), ex([5, [[0, 1], [1, 2], [2, 3], [3, 4]]], 1)),
        tests=([1, []], [3, []], [3, [[0, 1], [1, 0]]], [20000, [[i, i + 2] for i in range(19998)]]),
        solve=count_components, brute=slow_components, gen=lambda r: (lambda n: [n, _edges(r, n, 0.2)])(r.randint(1, 7)),
    ),
    Spec(
        id="redundant-connection", title="The Link That Makes a Loop", difficulty="intermediate", topic="graphs",
        tags=(T, "union find"), function="redundant_connection", params=("edges",),
        statement=(
            "A tree of n nodes (numbered 1 to n) had one extra link added, so `edges` has n links and one loop. "
            "Return the link that can be removed to leave a tree; if several can, return the one that comes last in `edges`."
        ),
        constraints=("3 ≤ n ≤ 1,000",),
        examples=(ex([[[1, 2], [1, 3], [2, 3]]], [2, 3]), ex([[[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]], [1, 4])),
        tests=([[[1, 2], [2, 3], [1, 3]]], [[[1, 3], [3, 4], [1, 5], [3, 5], [2, 3]]], [[[2, 3], [1, 2], [1, 3]]], [[[i, i + 1] for i in range(1, 1000)] + [[1, 1000]]]),
        solve=redundant_connection, brute=slow_redundant, brute_tests=False, gen=_tree_plus_edge,
    ),
    Spec(
        id="word-ladder", title="Shortest Word Ladder", difficulty="intermediate", topic="graphs",
        tags=(T, "bfs", "strings"), function="ladder_length", params=("begin", "end", "words"),
        statement=(
            "Change `begin` into `end` one letter at a time; every word in between must be in `words`. Return the "
            "number of words in the shortest such ladder (counting begin and end), or 0 if there is none."
        ),
        constraints=("1 ≤ len(begin) ≤ 10", "1 ≤ len(words) ≤ 5,000", "all words have the same length"),
        examples=(ex(["hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]], 5, "hit → hot → dot → dog → cog."),
                  ex(["hit", "cog", ["hot", "dot", "dog", "lot", "log"]], 0)),
        tests=(["a", "c", ["a", "b", "c"]], ["ab", "ab", ["ab"]], ["hot", "dog", ["hot", "dog"]],
               ["aaaa", "zzzz", ["".join(chr(97 + (i >> (5 * k)) % 26) for k in range(4)) for i in range(5000)] + ["zzzz", "zaaa", "zzaa", "zzza"]]),
        solve=ladder_length, brute=slow_ladder, brute_tests=False, gen=_ladder,
    ),
    Spec(
        id="cheapest-flights", title="Cheapest Flight Within K Stops", difficulty="advanced", topic="graphs",
        tags=(T, "shortest path", "bellman-ford"), function="cheapest_flight", params=("n", "flights", "src", "dst", "k"),
        statement=(
            "An airline has `n` cities; each [from, to, price] in `flights` is a one-way flight. Return the cheapest "
            "price from `src` to `dst` with at most `k` stops in between, or -1 if there is no such route."
        ),
        constraints=("1 ≤ n ≤ 100", "0 ≤ len(flights) ≤ 4,950", "0 ≤ k < n"),
        examples=(ex([4, [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]], 0, 3, 1], 700),
                  ex([3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1], 200), ex([3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0], 500)),
        tests=([2, [], 0, 1, 1], [2, [[0, 1, 5]], 0, 1, 0], [3, [[0, 1, 1], [1, 2, 1]], 0, 2, 0], [100, [[i, i + 1, 1] for i in range(99)] + [[0, 99, 500]], 0, 99, 98]),
        solve=cheapest_flight, brute=slow_flight, gen=_flights,
    ),
    Spec(
        id="connect-all-points", title="Cheapest Way to Connect Every Warehouse", difficulty="advanced", topic="graphs",
        tags=(T, "minimum spanning tree"), function="connect_points", params=("points",),
        statement=(
            "Linking two warehouses at (x1, y1) and (x2, y2) costs |x1 - x2| + |y1 - y2|. Return the cheapest total cost "
            "to link all of them so every warehouse can reach every other."
        ),
        constraints=("1 ≤ len(points) ≤ 1,000", "points are distinct"),
        examples=(ex([[[0, 0], [2, 2], [3, 10], [5, 2], [7, 0]]], 20), ex([[[3, 12], [-2, 5], [-4, 1]]], 18)),
        tests=([[[0, 0]]], [[[0, 0], [1, 1]]], [[[0, 0], [1, 0], [2, 0]]], [[[(i * 37) % 1000, (i * 101) % 1000] for i in range(500)]]),
        solve=connect_points, brute=slow_connect, gen=lambda r: [[list(p) for p in r.sample([(x, y) for x in range(6) for y in range(6)], r.randint(1, 7))]],
    ),
]
