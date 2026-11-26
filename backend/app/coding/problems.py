"""The coding problem bank, read from app/coding/bank/<topic>.json.

The JSON holds each problem's statement, examples, hidden tests and their expected outputs. It is
built and checked by tools/coding_bank (reference solutions, cross-checked against slow ones on
random inputs), which never ships: production only reads the JSON, and never runs problem code.

Problems are written for InterAct on classic interview patterns. Statements are our own wording;
nothing is copied from LeetCode, GeeksforGeeks or CodeChef.
"""

import json
import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any

from app.coding.structures import normalise
from app.models.enums import Difficulty

BANK = Path(__file__).with_name("bank")
LEVELS = [Difficulty.BEGINNER, Difficulty.INTERMEDIATE, Difficulty.ADVANCED]


def camel(name: str) -> str:
    head, *rest = name.split("_")
    return head + "".join(part.capitalize() for part in rest)


def canonical(value: Any, compare: str = "exact") -> str:
    """A value as comparable JSON: 2.0 and 2 are the same, tuples are lists, True stays true (not 1),
    and, for problems whose answer may come in any order, the order is ignored."""
    def norm(v: Any) -> Any:
        if isinstance(v, bool) or v is None or isinstance(v, str):
            return v
        if isinstance(v, int):
            return v
        if isinstance(v, float):
            return int(v) if v.is_integer() else round(v, 6)
        if isinstance(v, list | tuple):
            return [norm(x) for x in v]
        if isinstance(v, dict):
            return {str(k): norm(x) for k, x in v.items()}
        raise TypeError(f"not a JSON value: {type(v).__name__}")

    return json.dumps(normalise(norm(value), compare), separators=(",", ":"), sort_keys=True)


_TREE_PY = (
    "# class TreeNode:\n"
    "#     def __init__(self, val=0, left=None, right=None):\n"
    "#         self.val, self.left, self.right = val, left, right\n"
)
_LIST_PY = (
    "# class ListNode:\n"
    "#     def __init__(self, val=0, next=None):\n"
    "#         self.val, self.next = val, next\n"
)
_TREE_JS = "// class TreeNode { constructor(val = 0, left = null, right = null) { ... } }\n"
_LIST_JS = "// class ListNode { constructor(val = 0, next = null) { ... } }\n"


@dataclass(frozen=True)
class Problem:
    id: str
    title: str
    difficulty: Difficulty
    topic: str
    tags: tuple[str, ...]
    kind: str
    function: str
    params: tuple[str, ...]
    types: tuple[str | None, ...]
    returns: str | None
    compare: str
    methods: tuple[tuple[str, tuple[str, ...]], ...]
    statement: str
    constraints: tuple[str, ...]
    examples: tuple[dict[str, Any], ...]
    tests: tuple[dict[str, Any], ...]

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "Problem":
        return cls(
            id=data["id"], title=data["title"], difficulty=Difficulty(data["difficulty"]), topic=data["topic"],
            tags=tuple(data["tags"]), kind=data["kind"], function=data["function"], params=tuple(data["params"]),
            types=tuple(data["types"]), returns=data["returns"], compare=data["compare"],
            methods=tuple((name, tuple(params)) for name, params in data["methods"]),
            statement=data["statement"], constraints=tuple(data["constraints"]),
            examples=tuple(data["examples"]), tests=tuple(data["tests"]),
        )

    @property
    def js_function(self) -> str:
        return self.function if self.kind == "design" else camel(self.function)

    @property
    def hidden(self) -> tuple[list[Any], ...]:
        return tuple(test["args"] for test in self.tests)

    @property
    def hidden_answers(self) -> tuple[Any, ...]:
        return tuple(test["expected"] for test in self.tests)

    @cached_property
    def hidden_expected(self) -> list[str]:
        return [canonical(answer, self.compare) for answer in self.hidden_answers]

    def _notes(self, language: str) -> str:
        kinds = {*self.types, self.returns}
        tree, linked = ("tree" in kinds), bool(kinds & {"linked_list", "linked_lists"})
        if language == "python":
            return (_TREE_PY if tree else "") + (_LIST_PY if linked else "")
        return (_TREE_JS if tree else "") + (_LIST_JS if linked else "")

    def starter(self, language: str) -> str:
        notes = self._notes(language)
        if self.kind == "design":
            if language == "python":
                lines = [f"class {self.function}:", f"    def __init__({', '.join(('self', *self.params))}):", "        pass"]
                for name, params in self.methods:
                    lines += ["", f"    def {name}({', '.join(('self', *params))}):", "        pass"]
                return notes + "\n".join(lines) + "\n"
            lines = [f"class {self.function} {{", f"  constructor({', '.join(camel(p) for p in self.params)}) {{", "  }"]
            for name, params in self.methods:
                lines += ["", f"  {camel(name)}({', '.join(camel(p) for p in params)}) {{", "  }"]
            return notes + "\n".join([*lines, "}"]) + "\n"
        if language == "python":
            return notes + f"def {self.function}({', '.join(self.params)}):\n    # Write your solution here\n    pass\n"
        names = ", ".join(camel(p) for p in self.params)
        return notes + f"function {self.js_function}({names}) {{\n  // Write your solution here\n}}\n"


def _load() -> tuple[Problem, ...]:
    problems: list[Problem] = []
    for path in sorted(BANK.glob("*.json")):
        problems.extend(Problem.from_json(item) for item in json.loads(path.read_text()))
    return tuple(problems)


PROBLEMS: tuple[Problem, ...] = _load()
BY_ID: dict[str, Problem] = {problem.id: problem for problem in PROBLEMS}

# Words people use for a topic, mapped to the words in the bank's topics and tags.
SYNONYMS = {
    "dp": "dynamic programming", "memoization": "dynamic programming", "memoisation": "dynamic programming",
    "tabulation": "dynamic programming", "knapsack": "dynamic programming",
    "bfs": "graphs", "dfs": "graphs", "graph": "graphs", "dijkstra": "graphs shortest path",
    "topological": "graphs", "union": "union find", "dsu": "union find", "disjoint": "union find",
    "bst": "trees binary search tree", "tree": "trees", "traversal": "trees",
    "linked": "linked list", "ll": "linked list",
    "hashmap": "hashing", "hash": "hashing", "map": "hashing", "dictionary": "hashing", "set": "hashing",
    "array": "arrays", "string": "strings", "pointer": "two pointers", "window": "sliding window",
    "prefix": "prefix sums", "sort": "sorting", "search": "binary search", "queue": "queue", "deque": "queue",
    "stack": "stack", "monotonic": "stack queue", "heap": "heap", "priority": "heap", "recursion": "backtracking",
    "backtrack": "backtracking", "permutation": "backtracking", "subset": "backtracking", "trie": "trie",
    "prefix tree": "trie", "greedy": "greedy", "bit": "bit manipulation", "bitmask": "bit manipulation",
    "number": "math", "maths": "math", "interval": "intervals", "grid": "matrix", "matrix": "matrix",
    "dsa": "", "algorithm": "", "algorithms": "", "data": "", "structure": "", "structures": "",
}


def _terms(text: str) -> set[str]:
    words = re.findall(r"[a-z]+", text.lower())
    expanded = " ".join(SYNONYMS.get(word, word) for word in words)
    return {word.rstrip("s") for word in re.findall(r"[a-z]+", expanded) if len(word) > 2}


def matches_topic(problem: Problem, topic_text: str) -> bool:
    return bool(_terms(topic_text) & _terms(" ".join([problem.topic.replace("-", " "), *problem.tags])))


def pick(topic_text: str, difficulty: Difficulty, used: set[str], seed: str) -> Problem:
    """A problem for this interview: unused, at `difficulty` (or the nearest level with one left),
    preferring the topic's own problems. Deterministic for the same interview and history."""
    wanted = _terms(topic_text)
    by_distance = sorted(LEVELS, key=lambda level: abs(LEVELS.index(level) - LEVELS.index(difficulty)))
    for level in by_distance:
        choices = [p for p in PROBLEMS if p.difficulty is level and p.id not in used]
        if choices:
            def rank(problem: Problem) -> tuple[int, int]:
                topic_words = _terms(problem.topic.replace("-", " "))
                tag_words = _terms(" ".join(problem.tags) + " " + problem.title)
                score = 3 * len(wanted & topic_words) + len(wanted & tag_words)
                return (-score, hash_key(seed, problem.id))
            return min(choices, key=rank)
    return PROBLEMS[hash_key(seed, "any") % len(PROBLEMS)]  # Every problem used: start again.


def hash_key(*parts: str) -> int:
    """A stable hash (Python's own hash() changes between runs)."""
    value = 2166136261
    for byte in "|".join(parts).encode():
        value = ((value ^ byte) * 16777619) & 0xFFFFFFFF
    return value
