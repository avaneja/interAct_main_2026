"""How a coding problem is written before it goes into the bank (app/coding/bank/*.json).

A Spec holds everything the bank stores, plus what it must not store: the reference solution
(`solve`), an optional slow but obviously correct one (`brute`) and a random-input generator
(`gen`). build.py runs them here, on a developer's machine, to work out every expected output and
to cross-check the two solutions; production only ever reads the resulting JSON.
"""

import random
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

LEVELS = ("beginner", "intermediate", "advanced")
KINDS = ("function", "design")
TYPES = (None, "tree", "linked_list", "linked_lists")
COMPARES = ("exact", "any_order", "any_order_nested")


@dataclass(frozen=True)
class Spec:
    id: str
    title: str
    difficulty: str
    topic: str
    tags: tuple[str, ...]
    # A function's name (snake_case; JavaScript gets camelCase), or a design problem's class name.
    function: str
    # A function's parameters, or a design class's constructor parameters.
    params: tuple[str, ...]
    statement: str
    constraints: tuple[str, ...]
    # (arguments, the expected output worked out by hand, explanation or None).
    examples: tuple[tuple[list[Any], Any, str | None], ...]
    tests: tuple[list[Any], ...]
    solve: Callable[..., Any] = field(repr=False)
    brute: Callable[..., Any] | None = field(default=None, repr=False)
    gen: Callable[[random.Random], list[Any]] | None = field(default=None, repr=False)
    kind: str = "function"
    types: tuple[str | None, ...] = ()
    returns: str | None = None
    compare: str = "exact"
    # Design problems: each method's name (snake_case) and parameters.
    methods: tuple[tuple[str, tuple[str, ...]], ...] = ()
    # False when the slow solution is too slow for the hidden tests (it still checks the random inputs).
    brute_tests: bool = True


def ex(args: list[Any], want: Any, why: str | None = None) -> tuple[list[Any], Any, str | None]:
    return (args, want, why)
