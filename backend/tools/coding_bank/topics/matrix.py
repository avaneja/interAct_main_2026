"""Matrices and grids (more of them; the first one is in core.py)."""

import itertools
from collections import deque
from functools import lru_cache

from tools.coding_bank.kit import ints
from tools.coding_bank.spec import Spec, ex

T = "matrix"


def _grid(rng, rows_max=4, cols_max=4, lo=0, hi=9, square=False):
    rows = rng.randint(1, rows_max)
    cols = rows if square else rng.randint(1, cols_max)
    return [[rng.randint(lo, hi) for _ in range(cols)] for _ in range(rows)]


def transpose(matrix):
    return [list(col) for col in zip(*matrix)]


def diagonal_sum(mat):
    n = len(mat)
    return sum(mat[i][i] + mat[i][n - 1 - i] for i in range(n)) - (mat[n // 2][n // 2] if n % 2 else 0)


def flip_and_invert(image):
    return [[1 - v for v in reversed(row)] for row in image]


def is_toeplitz(matrix):
    return all(matrix[r][c] == matrix[r - 1][c - 1] for r in range(1, len(matrix)) for c in range(1, len(matrix[0])))


def slow_toeplitz(matrix):
    seen = {}
    for r, row in enumerate(matrix):
        for c, v in enumerate(row):
            if seen.setdefault(r - c, v) != v:
                return False
    return True


def lucky_numbers(matrix):
    row_mins = {min(row) for row in matrix}
    col_maxes = {max(col) for col in zip(*matrix)}
    return sorted(row_mins & col_maxes)


def _distinct_grid(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    values = rng.sample(range(1, 50), rows * cols)
    return [[values[r * cols:(r + 1) * cols] for r in range(rows)]]


def rotate_image(matrix):
    n = len(matrix)
    for r in range(n):
        for c in range(r + 1, n):
            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]
    for row in matrix:
        row.reverse()
    return matrix


def set_zeroes(matrix):
    rows = {r for r, row in enumerate(matrix) if 0 in row}
    cols = {c for row in matrix for c, v in enumerate(row) if v == 0}
    return [[0 if r in rows or c in cols else v for c, v in enumerate(row)] for r, row in enumerate(matrix)]


def slow_zeroes(matrix):
    out = [row[:] for row in matrix]
    for r, row in enumerate(matrix):
        for c, v in enumerate(row):
            if v == 0:
                for k in range(len(row)):
                    out[r][k] = 0
                for k in range(len(matrix)):
                    out[k][c] = 0
    return out


def game_of_life(board):
    rows, cols = len(board), len(board[0])

    def alive_near(r, c):
        return sum(
            board[r + dr][c + dc]
            for dr in (-1, 0, 1) for dc in (-1, 0, 1)
            if (dr or dc) and 0 <= r + dr < rows and 0 <= c + dc < cols
        )

    return [[1 if (n := alive_near(r, c)) == 3 or (n == 2 and board[r][c]) else 0 for c in range(cols)] for r in range(rows)]


def slow_life(board):
    alive = {(r, c) for r, row in enumerate(board) for c, v in enumerate(row) if v}
    out = []
    for r in range(len(board)):
        row = []
        for c in range(len(board[0])):
            n = sum((r + dr, c + dc) in alive for dr, dc in itertools.product((-1, 0, 1), repeat=2) if (dr, dc) != (0, 0))
            row.append(int(n == 3 or ((r, c) in alive and n == 2)))
        out.append(row)
    return out


def search_sorted_grid(matrix, target):
    r, c = 0, len(matrix[0]) - 1
    while r < len(matrix) and c >= 0:
        if matrix[r][c] == target:
            return True
        if matrix[r][c] > target:
            c -= 1
        else:
            r += 1
    return False


def _rows_and_cols_sorted(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    m = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            m[r][c] = max(m[r - 1][c] if r else 0, m[r][c - 1] if c else 0) + rng.randint(0, 3)
    return [m, rng.randint(0, 15)]


def maximal_square(matrix):
    rows, cols = len(matrix), len(matrix[0])
    side = [[0] * (cols + 1) for _ in range(rows + 1)]
    best = 0
    for r in range(rows):
        for c in range(cols):
            if matrix[r][c] == "1":
                side[r + 1][c + 1] = 1 + min(side[r][c], side[r][c + 1], side[r + 1][c])
                best = max(best, side[r + 1][c + 1])
    return best * best


def slow_square(matrix):
    rows, cols = len(matrix), len(matrix[0])
    best = 0
    for r, c in itertools.product(range(rows), range(cols)):
        for k in range(1, min(rows - r, cols - c) + 1):
            if all(matrix[r + i][c + j] == "1" for i in range(k) for j in range(k)):
                best = max(best, k * k)
    return best


def maximal_rectangle(matrix):
    if not matrix:
        return 0
    heights, best = [0] * len(matrix[0]), 0
    for row in matrix:
        heights = [h + 1 if v == "1" else 0 for h, v in zip(heights, row)]
        stack = []
        for i, h in enumerate(heights + [0]):
            start = i
            while stack and stack[-1][1] >= h:
                start, height = stack.pop()
                best = max(best, height * (i - start))
            stack.append((start, h))
    return best


def slow_rectangle(matrix):
    rows, cols = len(matrix), len(matrix[0])
    best = 0
    for r1, r2 in itertools.combinations_with_replacement(range(rows), 2):
        for c1, c2 in itertools.combinations_with_replacement(range(cols), 2):
            if all(matrix[r][c] == "1" for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)):
                best = max(best, (r2 - r1 + 1) * (c2 - c1 + 1))
    return best


def _binary_rows(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    return [["".join(rng.choice("0111") for _ in range(cols)) for _ in range(rows)]]


def longest_increasing_path(matrix):
    rows, cols = len(matrix), len(matrix[0])

    @lru_cache(maxsize=None)
    def longest(r, c):
        return 1 + max(
            (longest(nr, nc) for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
             if 0 <= nr < rows and 0 <= nc < cols and matrix[nr][nc] > matrix[r][c]),
            default=0,
        )

    best = max(longest(r, c) for r in range(rows) for c in range(cols))
    longest.cache_clear()
    return best


def slow_increasing_path(matrix):
    """Process cells from largest to smallest value; each takes 1 + the best larger neighbour."""
    rows, cols = len(matrix), len(matrix[0])
    best = {}
    for value, r, c in sorted(((matrix[r][c], r, c) for r in range(rows) for c in range(cols)), reverse=True):
        best[(r, c)] = 1 + max(
            [best[(nr, nc)] for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
             if (nr, nc) in best and matrix[nr][nc] > value] or [0]
        )
    return max(best.values())


def pacific_atlantic(heights):
    rows, cols = len(heights), len(heights[0])

    def reach(starts):
        seen, queue = set(starts), deque(starts)
        while queue:
            r, c = queue.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and heights[nr][nc] >= heights[r][c]:
                    seen.add((nr, nc))
                    queue.append((nr, nc))
        return seen

    pacific = reach([(0, c) for c in range(cols)] + [(r, 0) for r in range(rows)])
    atlantic = reach([(rows - 1, c) for c in range(cols)] + [(r, cols - 1) for r in range(rows)])
    return sorted([r, c] for r, c in pacific & atlantic)


def slow_pacific(heights):
    rows, cols = len(heights), len(heights[0])
    out = []
    for r0, c0 in itertools.product(range(rows), range(cols)):
        seen, stack, oceans = {(r0, c0)}, [(r0, c0)], set()
        while stack:
            r, c = stack.pop()
            if r == 0 or c == 0:
                oceans.add("P")
            if r == rows - 1 or c == cols - 1:
                oceans.add("A")
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and heights[nr][nc] <= heights[r][c]:
                    seen.add((nr, nc))
                    stack.append((nr, nc))
        if oceans == {"P", "A"}:
            out.append([r0, c0])
    return out


def dungeon_health(dungeon):
    rows, cols = len(dungeon), len(dungeon[0])
    need = [[float("inf")] * (cols + 1) for _ in range(rows + 1)]
    need[rows][cols - 1] = need[rows - 1][cols] = 1
    for r in range(rows - 1, -1, -1):
        for c in range(cols - 1, -1, -1):
            need[r][c] = max(1, min(need[r + 1][c], need[r][c + 1]) - dungeon[r][c])
    return need[0][0]


def slow_dungeon(dungeon):
    rows, cols = len(dungeon), len(dungeon[0])
    best = float("inf")
    for downs in itertools.combinations(range(rows + cols - 2), rows - 1):
        r = c = 0
        health = low = dungeon[0][0]
        for step in range(rows + cols - 2):
            if step in downs:
                r += 1
            else:
                c += 1
            health += dungeon[r][c]
            low = min(low, health)
        best = min(best, max(1, 1 - low))
    return best


_BIG = [[(r * 31 + c * 17) % 100 for c in range(100)] for r in range(100)]

SPECS = [
    Spec(
        id="transpose", title="Transpose a Grid", difficulty="beginner", topic="matrix",
        tags=(T, "arrays"), function="transpose", params=("matrix",),
        statement="Return the transpose of `matrix`: row i of the result is column i of the input.",
        constraints=("1 ≤ rows, columns ≤ 1,000", "rows × columns ≤ 100,000"),
        examples=(ex([[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], [[1, 4, 7], [2, 5, 8], [3, 6, 9]]), ex([[[1, 2, 3], [4, 5, 6]]], [[1, 4], [2, 5], [3, 6]])),
        tests=([[[1]]], [[[1, 2]]], [[[1], [2]]], [_BIG]),
        solve=transpose, brute=lambda m: [[m[r][c] for r in range(len(m))] for c in range(len(m[0]))], gen=lambda r: [_grid(r)],
    ),
    Spec(
        id="diagonal-sum", title="Sum of Both Diagonals", difficulty="beginner", topic="matrix",
        tags=(T,), function="diagonal_sum", params=("mat",),
        statement="Return the sum of the main diagonal and the other diagonal of the square grid `mat`, counting the centre only once.",
        constraints=("1 ≤ n ≤ 100",),
        examples=(ex([[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], 25), ex([[[1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1]]], 8)),
        tests=([[[5]]], [[[1, 2], [3, 4]]], [[[0, 0, 0], [0, 7, 0], [0, 0, 0]]], [_BIG]),
        solve=diagonal_sum,
        brute=lambda m: sum(v for r, row in enumerate(m) for c, v in enumerate(row) if r == c or r + c == len(m) - 1),
        gen=lambda r: [_grid(r, square=True)],
    ),
    Spec(
        id="flip-and-invert", title="Mirror and Invert a Picture", difficulty="beginner", topic="matrix",
        tags=(T, "two pointers"), function="flip_and_invert", params=("image",),
        statement="`image` holds 0s and 1s. Reverse each row, then swap every 0 and 1, and return the result.",
        constraints=("1 ≤ rows, columns ≤ 100",),
        examples=(ex([[[1, 1, 0], [1, 0, 1], [0, 0, 0]]], [[1, 0, 0], [0, 1, 0], [1, 1, 1]]),),
        tests=([[[1]]], [[[0, 1]]], [[[1, 1], [0, 0]]], [[[(r + c) % 2 for c in range(100)] for r in range(100)]]),
        solve=flip_and_invert, brute=lambda img: [[int(not row[len(row) - 1 - c]) for c in range(len(row))] for row in img],
        gen=lambda r: [_grid(r, hi=1)],
    ),
    Spec(
        id="toeplitz-matrix", title="Is Every Diagonal Constant?", difficulty="beginner", topic="matrix",
        tags=(T,), function="is_toeplitz", params=("matrix",),
        statement="Return true if every top-left to bottom-right diagonal of `matrix` holds a single repeated value.",
        constraints=("1 ≤ rows, columns ≤ 100",),
        examples=(ex([[[1, 2, 3, 4], [5, 1, 2, 3], [9, 5, 1, 2]]], True), ex([[[1, 2], [2, 2]]], False)),
        tests=([[[1]]], [[[1, 2, 3]]], [[[1], [2]]], [[[(c - r) % 7 for c in range(100)] for r in range(100)]]),
        solve=is_toeplitz, brute=slow_toeplitz,
        gen=lambda r: [r.choice([_grid(r, hi=2), [[(c - row) % 3 for c in range(3)] for row in range(r.randint(1, 3))]])],
    ),
    Spec(
        id="lucky-numbers", title="Smallest in Its Row, Largest in Its Column", difficulty="beginner", topic="matrix",
        tags=(T,), function="lucky_numbers", params=("matrix",),
        statement="`matrix` has distinct values. Return, in increasing order, every value that is the smallest in its row and the largest in its column.",
        constraints=("1 ≤ rows, columns ≤ 50",),
        examples=(ex([[[3, 7, 8], [9, 11, 13], [15, 16, 17]]], [15]), ex([[[1, 10, 4, 2], [9, 3, 8, 7], [15, 16, 17, 12]]], [12])),
        tests=([[[1]]], [[[1, 2]]], [[[2], [1]]], [[[r * 50 + c for c in range(50)] for r in range(50)]]),
        solve=lucky_numbers,
        brute=lambda m: sorted(v for r, row in enumerate(m) for c, v in enumerate(row) if v == min(row) and v == max(x[c] for x in m)),
        gen=_distinct_grid,
    ),
    Spec(
        id="rotate-image", title="Rotate a Square Picture", difficulty="intermediate", topic="matrix",
        tags=(T, "in place"), function="rotate_image", params=("matrix",),
        statement="Rotate the n × n `matrix` 90 degrees clockwise in place (without making another grid), and return it.",
        constraints=("1 ≤ n ≤ 100",),
        examples=(ex([[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], [[7, 4, 1], [8, 5, 2], [9, 6, 3]]),),
        tests=([[[1]]], [[[1, 2], [3, 4]]], [[[5, 1, 9, 11], [2, 4, 8, 10], [13, 3, 6, 7], [15, 14, 12, 16]]], [_BIG]),
        solve=rotate_image, brute=lambda m: [list(row) for row in zip(*m[::-1])], gen=lambda r: [_grid(r, square=True)],
    ),
    Spec(
        id="set-matrix-zeroes", title="Spread the Zeros", difficulty="intermediate", topic="matrix",
        tags=(T, "in place"), function="set_zeroes", params=("matrix",),
        statement="Wherever `matrix` holds a 0, set that cell's whole row and column to 0. Return the result. Can you do it with O(1) extra space?",
        constraints=("1 ≤ rows, columns ≤ 200",),
        examples=(ex([[[1, 1, 1], [1, 0, 1], [1, 1, 1]]], [[1, 0, 1], [0, 0, 0], [1, 0, 1]]),
                  ex([[[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]], [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]])),
        tests=([[[0]]], [[[1]]], [[[1, 0]]], [[[0 if (r * c) % 97 == 50 else 1 for c in range(100)] for r in range(100)]]),
        solve=set_zeroes, brute=slow_zeroes, gen=lambda r: [_grid(r, hi=3)],
    ),
    Spec(
        id="game-of-life", title="One Step of the Game of Life", difficulty="intermediate", topic="matrix",
        tags=(T, "simulation"), function="game_of_life", params=("board",),
        statement=(
            "Each cell is alive (1) or dead (0) and has up to eight neighbours. A live cell with 2 or 3 live neighbours "
            "stays alive; a dead cell with exactly 3 comes alive; every other cell is dead next. Return the next board."
        ),
        constraints=("1 ≤ rows, columns ≤ 100",),
        examples=(ex([[[0, 1, 0], [0, 0, 1], [1, 1, 1], [0, 0, 0]]], [[0, 0, 0], [1, 0, 1], [0, 1, 1], [0, 1, 0]]), ex([[[1, 1], [1, 0]]], [[1, 1], [1, 1]])),
        tests=([[[1]]], [[[0, 1, 0]]], [[[1, 1, 1]]], [[[(r * r + c) % 3 % 2 for c in range(100)] for r in range(100)]]),
        solve=game_of_life, brute=slow_life, gen=lambda r: [_grid(r, hi=1)],
    ),
    Spec(
        id="search-sorted-grid-ii", title="Find a Value Where Rows and Columns Are Sorted", difficulty="intermediate",
        topic="matrix", tags=(T, "binary search", "two pointers"), function="search_sorted_grid", params=("matrix", "target"),
        statement="Every row and every column of `matrix` is sorted increasingly. Return true if `target` is in it, in O(rows + columns).",
        constraints=("1 ≤ rows, columns ≤ 300",),
        examples=(ex([[[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24], [18, 21, 23, 26, 30]], 5], True),
                  ex([[[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24], [18, 21, 23, 26, 30]], 20], False)),
        tests=([[[1]], 1], [[[1]], 0], [[[1, 3], [2, 4]], 2], [[[r * 2 + c * 3 for c in range(150)] for r in range(150)], 449]),
        solve=search_sorted_grid, brute=lambda m, t: any(t in row for row in m), gen=_rows_and_cols_sorted,
    ),
    Spec(
        id="maximal-square", title="Largest Square of 1s", difficulty="advanced", topic="matrix",
        tags=(T, "dynamic programming"), function="maximal_square", params=("matrix",),
        statement="`matrix` is a list of strings of '0' and '1'. Return the area of the largest square made only of '1's.",
        constraints=("1 ≤ rows, columns ≤ 300",),
        examples=(ex([["10100", "10111", "11111", "10010"]], 4), ex([["01", "10"]], 1), ex([["0"]], 0)),
        tests=([["1"]], [["11", "11"]], [["111", "101", "111"]], [["".join("1" if (r * c) % 13 else "0" for c in range(150)) for r in range(150)]]),
        solve=maximal_square, brute=slow_square, brute_tests=False, gen=_binary_rows,
    ),
    Spec(
        id="maximal-rectangle", title="Largest Rectangle of 1s", difficulty="advanced", topic="matrix",
        tags=(T, "stack", "dynamic programming"), function="maximal_rectangle", params=("matrix",),
        statement="`matrix` is a list of strings of '0' and '1'. Return the area of the largest rectangle made only of '1's.",
        constraints=("1 ≤ rows, columns ≤ 200",),
        examples=(ex([["10100", "10111", "11111", "10010"]], 6), ex([["0"]], 0), ex([["1"]], 1)),
        tests=([["01"]], [["11", "11"]], [["101", "111"]], [["".join("1" if (r * c) % 13 else "0" for c in range(150)) for r in range(150)]]),
        solve=maximal_rectangle, brute=slow_rectangle, brute_tests=False, gen=_binary_rows,
    ),
    Spec(
        id="longest-increasing-path", title="Longest Climbing Path in a Grid", difficulty="advanced", topic="matrix",
        tags=(T, "dfs", "memoisation"), function="longest_increasing_path", params=("matrix",),
        statement="Moving up, down, left or right, return the length of the longest path whose values strictly increase.",
        constraints=("1 ≤ rows, columns ≤ 200",),
        examples=(ex([[[9, 9, 4], [6, 6, 8], [2, 1, 1]]], 4, "1 → 2 → 6 → 9."), ex([[[3, 4, 5], [3, 2, 6], [2, 2, 1]]], 4), ex([[[1]]], 1)),
        tests=([[[1, 2]]], [[[2, 2]]], [[[1, 2, 3], [6, 5, 4], [7, 8, 9]]], [_BIG]),
        solve=longest_increasing_path, brute=slow_increasing_path, gen=lambda r: [_grid(r, hi=6)],
    ),
    Spec(
        id="two-oceans", title="Cells That Drain to Both Oceans", difficulty="advanced", topic="matrix",
        tags=(T, "bfs", "graphs"), function="pacific_atlantic", params=("heights",),
        statement=(
            "An island's heights are given. The Pacific touches the top and left edges, the Atlantic the bottom and "
            "right. Water flows to a neighbour (up, down, left, right) that is no higher. Return, sorted, every [row, "
            "col] from which water can reach both oceans."
        ),
        constraints=("1 ≤ rows, columns ≤ 200",),
        examples=(ex([[[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]],
                     [[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]]), ex([[[1]]], [[0, 0]])),
        tests=([[[1, 2]]], [[[2, 1], [1, 2]]], [[[3, 3, 3], [3, 1, 3], [3, 3, 3]]], [[[(r * 7 + c * 3) % 20 for c in range(60)] for r in range(60)]]),
        solve=pacific_atlantic, brute=slow_pacific, brute_tests=False, gen=lambda r: [_grid(r, hi=4)],
    ),
    Spec(
        id="dungeon-health", title="Lowest Starting Health Through a Dungeon", difficulty="advanced", topic="matrix",
        tags=(T, "dynamic programming"), function="dungeon_health", params=("dungeon",),
        statement=(
            "A knight goes from the top-left to the bottom-right room, moving only right or down. Each room adds its "
            "value to their health (negative values hurt). Health must stay at least 1 at every moment. Return the "
            "lowest starting health that makes it."
        ),
        constraints=("1 ≤ rows, columns ≤ 200", "-1,000 ≤ dungeon[i][j] ≤ 1,000"),
        examples=(ex([[[-2, -3, 3], [-5, -10, 1], [10, 30, -5]]], 7), ex([[[0]]], 1)),
        tests=([[[5]]], [[[-5]]], [[[1, -3], [-2, 0]]], [[[(r * 37 + c * 11) % 41 - 25 for c in range(100)] for r in range(100)]]),
        solve=dungeon_health, brute=slow_dungeon, brute_tests=False, gen=lambda r: [_grid(r, lo=-6, hi=4)],
    ),
]
