"""Checking a coding answer: the browser runs the candidate's code on each hidden test and sends back
what it returned; the server compares those outputs with the expected ones, which never leave it.

The code runs in the candidate's own browser (Pyodide for Python, a Web Worker for JavaScript), so
the server never runs untrusted code. A determined candidate could send made-up outputs; this is a
practice tool, so the check is there to grade honest work fairly, not to stop cheating.
"""

import json
from typing import Any

from app.coding.problems import Problem, canonical
from app.schemas.interview import CodeSubmission

# What a problem looks like to the client: no reference solution and no hidden expected outputs.
TIME_LIMIT_MS = 10_000


def problem_view(problem: Problem) -> dict[str, Any]:
    return {
        "id": problem.id,
        "title": problem.title,
        "difficulty": problem.difficulty.value,
        "tags": list(problem.tags),
        "statement": problem.statement,
        "constraints": list(problem.constraints),
        "kind": problem.kind,
        "params": list(problem.params),
        # Per parameter: "tree" or "linked_list" (passed as TreeNode / ListNode), or null (a plain value).
        "types": list(problem.types),
        "returns": problem.returns,
        # "exact", or "any_order" / "any_order_nested" when the answer's order does not matter.
        "compare": problem.compare,
        # Design problems: the class's methods, with snake_case names (JavaScript uses camelCase).
        "methods": [{"name": name, "params": list(params)} for name, params in problem.methods],
        "function": {"python": problem.function, "javascript": problem.js_function},
        "starter": {"python": problem.starter("python"), "javascript": problem.starter("javascript")},
        "examples": [
            {"args": example["args"], "expected": example["expected"], "explanation": example["explanation"]}
            for example in problem.examples
        ],
        "hidden_inputs": [list(args) for args in problem.hidden],
        "time_limit_ms": TIME_LIMIT_MS,
    }


def problem_prompt(problem: Problem) -> str:
    """The question text kept on the question row: what the interviewer and the grader read."""
    examples = "\n".join(
        f"Example: {problem.function}({', '.join(json.dumps(arg) for arg in example['args'])}) "
        f"returns {json.dumps(example['expected'])}"
        for example in problem.examples
    )
    return f"Coding problem: {problem.title}. {problem.statement}\n{examples}"


def _same(output: str | None, expected: str, compare: str) -> bool:
    if output is None:
        return False
    try:
        return canonical(json.loads(output), compare) == expected
    except (ValueError, TypeError, RecursionError):
        return False


def grade(problem: Problem, submission: CodeSubmission) -> dict[str, Any]:
    """The submission with each hidden test marked passed or failed. A test with no result counts as failed."""
    expected = problem.hidden_expected
    runs = list(submission.results[: len(expected)])
    results = []
    for index, wanted in enumerate(expected):
        run = runs[index] if index < len(runs) else None
        passed = run is not None and run.error is None and _same(run.output, wanted, problem.compare)
        error = None if run is None else run.error
        results.append({"passed": passed, "error": error if run else "not run", "ms": run.ms if run else None})
    return {
        "problem_id": problem.id,
        "language": submission.language,
        "source": submission.source,
        "passed": sum(r["passed"] for r in results),
        "total": len(results),
        "results": results,
    }


def is_untouched(problem: Problem, code: dict[str, Any]) -> bool:
    """True when the submitted code is empty or still the starter code: there is nothing to grade."""
    source = "".join(code.get("source", "").split())
    return not source or source == "".join(problem.starter(code.get("language", "python")).split())
