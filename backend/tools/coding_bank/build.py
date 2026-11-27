"""Build the coding problem bank: python -m tools.coding_bank.build [--check] [--cases N]

For every Spec in tools/coding_bank/topics/*.py:
- the reference solution must give the hand-worked answer on every example;
- when the Spec has a slow solution and a random-input generator, both must agree on N random inputs;
- every hidden test's expected output is computed from the reference solution.
Then app/coding/bank/<topic>.json is written (or, with --check, compared with what is there).
"""

import argparse
import copy
import importlib
import json
import pkgutil
import random
import signal
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from app.coding.problems import canonical
from app.coding.structures import from_result, to_arg
from tools.coding_bank import topics
from tools.coding_bank.spec import COMPARES, KINDS, LEVELS, TYPES, Spec

BANK = Path(__file__).resolve().parents[2] / "app" / "coding" / "bank"
MAX_PROBLEM_BYTES = 400_000
SECONDS_PER_PROBLEM = 120  # A slow solution on too big an input is reported, not waited for.


class BankError(Exception):
    pass


def all_specs() -> list[Spec]:
    specs: list[Spec] = []
    for module in sorted(pkgutil.iter_modules(topics.__path__), key=lambda m: m.name):
        specs.extend(importlib.import_module(f"{topics.__name__}.{module.name}").SPECS)
    return specs


def run(spec: Spec, solution: Any, args: list[Any]) -> Any:
    """What `solution` returns for these arguments, as JSON-ready data."""
    args = copy.deepcopy(args)
    if spec.kind == "design":
        operations, values = args
        instance = solution(*values[0])
        out: list[Any] = [None]
        for name, call in zip(operations[1:], values[1:]):
            out.append(getattr(instance, name)(*call))
        return json.loads(json.dumps(out))
    kinds = spec.types or (None,) * len(args)
    result = solution(*(to_arg(value, kind) for value, kind in zip(args, kinds)))
    return json.loads(json.dumps(from_result(result, spec.returns)))


def same(spec: Spec, a: Any, b: Any) -> bool:
    """Compared exactly as the judge compares a candidate's answer (2.0 equals 2; order as allowed)."""
    return canonical(a, spec.compare) == canonical(b, spec.compare)


def check_shape(spec: Spec) -> None:
    def fail(why: str) -> None:
        raise BankError(f"{spec.id}: {why}")

    if spec.difficulty not in LEVELS:
        fail(f"unknown difficulty {spec.difficulty}")
    if spec.kind not in KINDS or spec.compare not in COMPARES or spec.returns not in TYPES:
        fail("unknown kind, compare or returns")
    if spec.types and (len(spec.types) != len(spec.params) or any(t not in TYPES for t in spec.types)):
        fail("types must name one type (or None) per parameter")
    if spec.kind == "design" and not spec.methods:
        fail("a design problem needs its methods")
    if not spec.examples or len(spec.tests) < 4:
        fail("needs at least one example and four hidden tests")
    model = [_shape(arg) for arg in spec.examples[0][0]]
    for args in [e[0] for e in spec.examples] + list(spec.tests):
        expected = 2 if spec.kind == "design" else len(spec.params)
        if not isinstance(args, list) or len(args) != expected:
            fail(f"a test must hold {expected} arguments: {str(args)[:80]}")
        if not all(_compatible(_shape(arg), m) for arg, m in zip(args, model)):
            fail(f"an argument has a different type from the first example's (wrapped once too often?): {str(args)[:80]}")


def _shape(value: Any) -> Any:
    """A value's type, and for a list its first item's: catches an argument wrapped once too often."""
    if isinstance(value, list):
        return ("list", _shape(value[0]) if value else None)
    return None if value is None else "number" if isinstance(value, int | float) and not isinstance(value, bool) else type(value).__name__


def _compatible(a: Any, b: Any) -> bool:
    if a is None or b is None:
        return True
    if isinstance(a, tuple) and isinstance(b, tuple):
        return _compatible(a[1], b[1])
    return a == b


def build(spec: Spec, cases: int) -> dict[str, Any]:
    check_shape(spec)
    examples = []
    for args, want, why in spec.examples:
        got = run(spec, spec.solve, args)
        if not same(spec, got, want):
            raise BankError(f"{spec.id}: the reference gives {str(got)[:120]} on an example worked out as {str(want)[:120]}")
        examples.append({"args": args, "expected": got, "explanation": why})
    tests = [{"args": args, "expected": run(spec, spec.solve, args)} for args in spec.tests]
    if spec.brute is not None:
        rng = random.Random(spec.id)
        inputs = [t["args"] for t in tests if spec.brute_tests and len(json.dumps(t["args"])) < 2_000]
        inputs += [spec.gen(rng) for _ in range(cases)] if spec.gen else []
        for args in inputs:
            fast, slow = run(spec, spec.solve, args), run(spec, spec.brute, args)
            if not same(spec, fast, slow):
                raise BankError(f"{spec.id}: the two solutions disagree on {str(args)[:160]}: {str(fast)[:80]} vs {str(slow)[:80]}")
    problem = {
        "id": spec.id, "title": spec.title, "difficulty": spec.difficulty, "topic": spec.topic,
        "tags": list(spec.tags), "kind": spec.kind, "function": spec.function, "params": list(spec.params),
        "types": list(spec.types) if spec.types else [None] * len(spec.params), "returns": spec.returns,
        "compare": spec.compare, "methods": [[name, list(params)] for name, params in spec.methods],
        "statement": spec.statement, "constraints": list(spec.constraints), "examples": examples, "tests": tests,
        "cross_checked": spec.brute is not None,
    }
    if len(json.dumps(problem)) > MAX_PROBLEM_BYTES:
        raise BankError(f"{spec.id}: too large; use smaller hidden tests")
    return problem


def build_bank(cases: int = 200) -> dict[str, list[dict[str, Any]]]:
    specs = all_specs()
    ids = [s.id for s in specs]
    duplicates = {i for i in ids if ids.count(i) > 1}
    if duplicates:
        raise BankError(f"duplicate ids: {sorted(duplicates)}")
    by_topic: dict[str, list[dict[str, Any]]] = defaultdict(list)
    def too_slow(signum, frame):
        raise BankError(f"{current}: took over {SECONDS_PER_PROBLEM} s (a slow solution on too big an input?)")

    previous = signal.signal(signal.SIGALRM, too_slow)
    try:
        for spec in specs:
            current = spec.id
            signal.alarm(SECONDS_PER_PROBLEM)
            by_topic[spec.topic].append(build(spec, cases))
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
    for problems in by_topic.values():
        problems.sort(key=lambda p: (LEVELS.index(p["difficulty"]), p["id"]))
    return dict(sorted(by_topic.items()))


def dump(problems: list[dict[str, Any]]) -> str:
    return json.dumps(problems, ensure_ascii=False, separators=(",", ":")) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the committed bank instead of writing it")
    parser.add_argument("--cases", type=int, default=200, help="random inputs per cross-checked problem")
    options = parser.parse_args()
    try:
        bank = build_bank(options.cases)
    except BankError as error:
        print(f"Bank error: {error}", file=sys.stderr)
        return 1
    stale = []
    for topic, problems in bank.items():
        path = BANK / f"{topic}.json"
        if options.check:
            if not path.exists() or path.read_text() != dump(problems):
                stale.append(topic)
        else:
            path.write_text(dump(problems))
    if not options.check:
        for old in BANK.glob("*.json"):
            if old.stem not in bank:
                old.unlink()
    total = sum(len(p) for p in bank.values())
    counts = {t: {lvl: sum(p["difficulty"] == lvl for p in ps) for lvl in LEVELS} for t, ps in bank.items()}
    for topic, levels in counts.items():
        print(f"{topic:22} " + "  ".join(f"{lvl[:3]} {n:2}" for lvl, n in levels.items()))
    print(f"{total} problems in {len(bank)} topics")
    if stale:
        print(f"Out of date: {', '.join(stale)}. Run: python -m tools.coding_bank.build", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
