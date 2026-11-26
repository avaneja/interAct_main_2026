"""The coding problem bank: every test is well formed and every reference solution is right."""

import pytest

from app.coding.problems import BY_ID, PROBLEMS, canonical, hash_key, pick
from app.models.enums import Difficulty

# Worked out by hand, independently of the reference solutions.
FIRST_EXAMPLE = {
    "pair-with-sum": [1, 3], "reverse-words": "progress makes practice", "clean-palindrome": True,
    "second-largest": 7, "running-total": [2, 7, 6, 10], "first-unique": 1, "balanced-brackets": True,
    "merge-sorted": [1, 2, 3, 4, 9, 10], "zeros-to-end": [3, 1, 7, 0, 0], "same-letters": True,
    "best-single-trade": 4, "power-of-two": True, "longest-distinct-run": 3,
    "group-by-letters": [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]], "merge-ranges": [[1, 6], [8, 10]],
    "find-in-rotated": 4, "kth-largest": 5, "products-of-others": [24, 12, 8, 6], "best-stretch": 6,
    "count-islands": 3, "most-frequent": [1, 2], "days-until-warmer": [1, 1, 4, 2, 1, 1, 0, 0],
    "count-primes": 4, "fewest-coins": 3, "spiral-order": [1, 2, 3, 6, 9, 8, 7, 4, 5], "longest-rising": 4,
    "edit-distance": 3, "shortest-grid-path": 4, "can-finish": True, "trapped-water": 6,
    "smallest-window": "BANC", "split-into-words": True, "signal-time": 2, "longest-mirror": "bab",
    "window-maximums": [3, 3, 5, 5, 6, 7], "subarrays-summing-to": 2, "largest-rectangle": 10,
}


def shape(value):
    """The type of a value and, for a list, of its first item: catches an argument wrapped once too often."""
    if isinstance(value, list):
        return ("list", shape(value[0]) if value else None)
    return type(value).__name__


def compatible(a, b):
    if a is None or b is None:
        return True
    if isinstance(a, tuple) and isinstance(b, tuple):
        return compatible(a[1], b[1])
    return a == b


def test_every_problem_has_a_hand_checked_answer_and_ids_are_unique():
    assert set(FIRST_EXAMPLE) == set(BY_ID)
    assert len(BY_ID) == len(PROBLEMS)


@pytest.mark.parametrize("problem", PROBLEMS, ids=lambda p: p.id)
def test_reference_solution_matches_the_hand_checked_answer(problem):
    assert canonical(problem.expected(problem.examples[0].args)) == canonical(FIRST_EXAMPLE[problem.id])


@pytest.mark.parametrize("problem", PROBLEMS, ids=lambda p: p.id)
def test_every_test_has_one_argument_per_parameter_of_the_right_shape(problem):
    model = [shape(arg) for arg in problem.examples[0].args]
    for args in [example.args for example in problem.examples] + list(problem.hidden):
        assert len(args) == len(problem.params), args
        assert all(compatible(shape(a), m) for a, m in zip(args, model)), (problem.id, str(args)[:80])
    assert len(problem.hidden) >= 4
    assert len(problem.hidden_expected) == len(problem.hidden)


@pytest.mark.parametrize("problem", PROBLEMS, ids=lambda p: p.id)
def test_starter_code_names_the_function(problem):
    assert problem.starter("python").startswith(f"def {problem.function}(")
    assert problem.starter("javascript").startswith(f"function {problem.js_function}(")
    assert "_" not in problem.js_function


def test_each_level_has_enough_problems():
    for level in Difficulty:
        assert sum(p.difficulty is level for p in PROBLEMS) >= 10


def test_canonical_treats_whole_floats_as_ints_and_keeps_booleans():
    assert canonical(2.0) == canonical(2)
    assert canonical(True) != canonical(1)
    assert canonical((1, [2.0])) == "[1,[2]]"


def test_pick_prefers_the_topic_and_never_repeats():
    chosen = pick("Dynamic programming", Difficulty.INTERMEDIATE, set(), "seed")
    assert chosen.difficulty is Difficulty.INTERMEDIATE and "dynamic programming" in chosen.tags
    again = pick("Dynamic programming", Difficulty.INTERMEDIATE, {chosen.id}, "seed")
    assert again.id != chosen.id
    assert pick("graphs", Difficulty.ADVANCED, set(), "s") == pick("graphs", Difficulty.ADVANCED, set(), "s")


def test_pick_moves_to_the_nearest_level_when_one_is_used_up():
    used = {p.id for p in PROBLEMS if p.difficulty is Difficulty.BEGINNER}
    assert pick("arrays", Difficulty.BEGINNER, used, "s").difficulty is Difficulty.INTERMEDIATE


def test_hash_key_is_stable():
    assert hash_key("a", "b") == hash_key("a", "b") != hash_key("b", "a")
