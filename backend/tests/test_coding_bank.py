"""The coding problem bank (app/coding/bank/*.json): well formed, enough problems per topic and
level, and identical to what tools/coding_bank builds from its checked reference solutions."""

import json
from collections import Counter

import pytest

from app.coding.problems import BANK, BY_ID, PROBLEMS, canonical, hash_key, matches_topic, pick
from app.coding.structures import build_list, build_tree, list_values, normalise, tree_values
from app.models.enums import Difficulty
from tools.coding_bank.build import build_bank, dump

# Every topic needs this many problems at each level.
PER_LEVEL = 5
TOPICS = {
    "arrays", "backtracking", "binary-search", "bit-manipulation", "dynamic-programming", "graphs", "greedy",
    "hashing", "heap", "intervals", "linked-list", "math", "matrix", "prefix-sums", "queue", "sliding-window",
    "sorting", "stack", "strings", "trees", "trie", "two-pointers",
}


def test_ids_are_unique():
    assert len(BY_ID) == len(PROBLEMS)


def test_the_bank_matches_its_checked_sources():
    """The JSON is exactly what the build tool makes from the reference solutions (examples checked
    against hand-worked answers; a few random cases cross-checked against the slow solutions)."""
    built = build_bank(cases=0)  # The build tool itself runs the random cross-checks in full.
    on_disk = {path.stem: path.read_text() for path in BANK.glob("*.json")}
    assert set(on_disk) == set(built), "Run: python -m tools.coding_bank.build"
    for topic, problems in built.items():
        assert on_disk[topic] == dump(problems), f"{topic}.json is out of date. Run: python -m tools.coding_bank.build"


def test_every_topic_has_enough_problems_at_every_level():
    counts = Counter((p.topic, p.difficulty) for p in PROBLEMS)
    assert {p.topic for p in PROBLEMS} == TOPICS
    for topic in TOPICS:
        for level in Difficulty:
            assert counts[(topic, level)] >= PER_LEVEL, f"{topic} has {counts[(topic, level)]} {level.value} problems"


@pytest.mark.parametrize("problem", PROBLEMS, ids=lambda p: p.id)
def test_every_problem_is_well_formed(problem):
    assert problem.statement and problem.examples and len(problem.tests) >= 4
    arity = 2 if problem.kind == "design" else len(problem.params)
    assert all(len(test["args"]) == arity for test in (*problem.examples, *problem.tests))
    assert len(problem.types) == len(problem.params)
    assert problem.starter("python").count(problem.function) >= 1
    assert problem.starter("javascript").count(problem.js_function) >= 1
    assert len(json.dumps([*problem.examples, *problem.tests])) < 400_000


def test_canonical_treats_whole_floats_as_ints_keeps_booleans_and_can_ignore_order():
    assert canonical(2.0) == canonical(2)
    assert canonical(True) != canonical(1)
    assert canonical((1, [2.0])) == "[1,[2]]"
    assert canonical([[2, 1], [3]], "any_order_nested") == canonical([[3], [1, 2]], "any_order_nested")
    assert canonical([[2, 1], [3]], "any_order") != canonical([[3], [1, 2]], "any_order")


def test_trees_and_linked_lists_round_trip_through_lists():
    for values in ([], [1], [1, 2, 3, None, 4], [5, None, 7, 8], [1, None, 2, None, 3]):
        assert tree_values(build_tree(values)) == values
    assert list_values(build_list([1, 2, 3])) == [1, 2, 3]
    assert normalise([[2, 1], [1]], "any_order_nested") == normalise([[1], [1, 2]], "any_order_nested")


def test_pick_prefers_the_topic_and_its_short_names():
    chosen = pick("DP", Difficulty.INTERMEDIATE, set(), "seed")
    assert chosen.difficulty is Difficulty.INTERMEDIATE and chosen.topic == "dynamic-programming"
    assert matches_topic(pick("BFS and DFS", Difficulty.ADVANCED, set(), "s"), "graphs")
    again = pick("DP", Difficulty.INTERMEDIATE, {chosen.id}, "seed")
    assert again.id != chosen.id
    assert pick("graphs", Difficulty.ADVANCED, set(), "s") == pick("graphs", Difficulty.ADVANCED, set(), "s")


def test_pick_moves_to_the_nearest_level_when_one_is_used_up():
    used = {p.id for p in PROBLEMS if p.difficulty is Difficulty.BEGINNER}
    assert pick("arrays", Difficulty.BEGINNER, used, "s").difficulty is Difficulty.INTERMEDIATE


def test_hash_key_is_stable():
    assert hash_key("a", "b") == hash_key("a", "b") != hash_key("b", "a")
