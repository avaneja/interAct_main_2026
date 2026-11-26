"""Coding problems inside an interview: chosen from the bank, solved in the editor, graded by hidden tests."""

import json
import uuid

import pytest
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coding import codeforces, judge
from app.coding.problems import BY_ID, PROBLEMS
from app.models import Answer
from app.schemas import CodeSubmission, InterviewConfig
from app.services.interview import CODING_COMPETENCY, CODING_FOLLOW_UP
from app.services.question_styles import coding_slots
from app.services.rubrics import tests_score as score_from_tests

ANSWER = "A detailed answer about the topic " * 7
CONTEXT = {"input_model": "TOPIC", "topic": "Dynamic programming", "level": "intermediate",
           "subtopics": ["memoisation", "tabulation"]}


def url(session_id, action=""):
    return f"/api/v1/sessions/{session_id}" + (f"/{action}" if action else "")


def started(client, coding_questions=1, count=5):
    session_id = client.post("/api/v1/sessions", json={"input_model": "TOPIC"}).json()["id"]
    config = {"question_type": "CONCEPTUAL", "difficulty": "intermediate", "question_count": count,
              "coding_questions": coding_questions}
    assert client.put(url(session_id, "context"), json=CONTEXT).status_code == 200
    assert client.put(url(session_id, "config"), json=config).status_code == 200
    assert client.post(url(session_id, "confirm")).status_code == 200
    return session_id, client.post(url(session_id, "start")).json()


def submit(client, session_id, question, text="", code=None):
    body = {"question_id": question["id"], "text": text}
    if code is not None:
        body["code"] = code
    return client.post(url(session_id, "answers"), json=body)


def solution(problem_view, right=True):
    """What the browser would send: the reference outputs (or wrong ones) for every hidden test."""
    problem = BY_ID[problem_view["id"]]
    outputs = [json.dumps(problem.expected(args)) if right else "null" for args in problem.hidden]
    return {"language": "python", "source": "def solve():\n    return 42  # my own code\n",
            "results": [{"output": output, "ms": 1.0} for output in outputs]}


def until_coding(client, session_id, question):
    while question["type"] != "CODING":
        question = submit(client, session_id, question, ANSWER).json()["next_question"]
    return question


# Planning


@pytest.mark.parametrize(("count", "k", "slots"), [(5, 1, {3}), (5, 2, {2, 4}), (10, 3, {3, 6, 8}), (5, 0, set())])
def test_coding_problems_are_spread_out_and_never_first(count, k, slots):
    assert coding_slots(count, k) == slots


def test_coding_is_not_a_question_style_and_at_most_three_are_asked():
    with pytest.raises(ValidationError):
        InterviewConfig.model_validate({"question_type": "CODING", "difficulty": "beginner", "question_count": 5})
    with pytest.raises(ValidationError):
        InterviewConfig.model_validate(
            {"question_type": "DIRECT", "difficulty": "beginner", "question_count": 5, "coding_questions": 4})


def test_the_plan_shows_where_the_coding_problems_are(client):
    session_id, _ = started(client, coding_questions=2)
    plan = client.get(url(session_id)).json()["plan"]
    assert [item["question_type"] for item in plan] == ["CONCEPTUAL", "CODING", "CONCEPTUAL", "CODING", "CONCEPTUAL"]
    assert plan[1]["competency"] == CODING_COMPETENCY


# Asking


def test_the_coding_question_shows_the_problem_but_never_the_hidden_answers(client):
    session_id, question = started(client)
    coding = until_coding(client, session_id, question)

    view = coding["coding"]
    problem = BY_ID[view["id"]]
    assert coding["sequence"] == 3 and coding["competency"] == CODING_COMPETENCY
    assert "dynamic programming" in problem.tags  # Matched to the topic.
    assert view["examples"][0]["expected"] == problem.expected(problem.examples[0].args)
    assert view["hidden_inputs"] == [list(args) for args in problem.hidden]
    assert view["starter"]["python"].startswith(f"def {problem.function}(")
    sent = json.dumps(coding)
    assert all(expected not in sent for expected in problem.hidden_expected if len(expected) > 6)


def test_a_coding_problem_needs_code_and_other_questions_refuse_it(client):
    session_id, question = started(client)
    assert submit(client, session_id, question, ANSWER, code=solution({"id": PROBLEMS[0].id})).status_code == 422
    coding = until_coding(client, session_id, question)
    assert submit(client, session_id, coding, "I would use a table.").status_code == 422
    assert submit(client, session_id, question, "").status_code in (409, 422)


def test_passing_code_without_an_explanation_gets_asked_for_its_reasoning(client, db_engine):
    session_id, question = started(client)
    coding = until_coding(client, session_id, question)

    result = submit(client, session_id, coding, code=solution(coding["coding"])).json()

    follow_up = result["next_question"]
    assert follow_up["follow_up"] == 1 and follow_up["prompt"] == CODING_FOLLOW_UP
    assert follow_up["coding"] is None
    with Session(db_engine) as db:
        stored = db.scalar(select(Answer).where(Answer.question_id == uuid.UUID(coding["id"])))
        assert stored.code_json["passed"] == stored.code_json["total"] == len(BY_ID[coding["coding"]["id"]].hidden)


def test_a_repeated_submit_of_the_same_code_is_not_an_error(client):
    session_id, question = started(client)
    coding = until_coding(client, session_id, question)
    code = solution(coding["coding"])
    first = submit(client, session_id, coding, "Bottom-up table.", code=code)
    again = submit(client, session_id, coding, "Bottom-up table.", code=code)
    assert first.status_code == again.status_code == 200
    assert again.json()["next_question"]["id"] == first.json()["next_question"]["id"]


# Grading and the report


def run_to_report(client, session_id, question, code_for):
    while question is not None:
        if question["type"] == "CODING" and question["follow_up"] == 0:
            reply = submit(client, session_id, question, "I fill a table bottom-up in O(n) time and space.",
                           code=code_for(question["coding"]))
        else:
            reply = submit(client, session_id, question, ANSWER)
        assert reply.status_code == 200, reply.text
        question = reply.json()["next_question"]
    assert client.post(url(session_id, "finish")).status_code == 200
    return client.get(url(session_id, "report")).json()["summary"]


def coding_entry(report):
    return next(entry for entry in report["questions"] if entry["type"] == "CODING")


def test_correctness_comes_from_the_tests_not_the_grader(client):
    session_id, question = started(client)
    report = run_to_report(client, session_id, question, lambda view: solution(view, right=False))

    entry = coding_entry(report)
    correctness = next(c for c in entry["evaluation"]["criteria"] if c["name"] == "correctness")
    assert correctness["score"] == 0
    assert correctness["reason"].startswith("Passed 0 of ")
    assert entry["coding"]["tests_passed"] == 0


def test_the_report_shows_the_code_and_similar_codeforces_problems(client):
    session_id, question = started(client)
    report = run_to_report(client, session_id, question, solution)

    entry = coding_entry(report)
    correctness = next(c for c in entry["evaluation"]["criteria"] if c["name"] == "correctness")
    assert correctness["score"] == 3
    assert {c["name"] for c in entry["evaluation"]["criteria"]} == {"correctness", "approach", "code_quality"}
    assert entry["coding"]["source"].startswith("def solve")
    assert entry["coding"]["tests_passed"] == entry["coding"]["tests_total"]
    links = entry["coding"]["practice"]
    assert links and all(1200 <= link["rating"] <= 1500 for link in links)
    assert links[0]["url"].startswith("https://codeforces.com/problemset/problem/")
    assert CODING_COMPETENCY in report["competencies"]


def test_untouched_starter_code_scores_zero_without_asking_a_model(client, db_engine):
    session_id, question = started(client)
    starter = lambda view: {"language": "python", "source": view["starter"]["python"], "results": []}
    report = run_to_report(client, session_id, question, starter)

    entry = coding_entry(report)
    assert entry["evaluation"]["score"] == 0
    assert entry["evaluation"]["insufficient_reason"] == "no code was written"


# The judge and the practice links


def test_the_judge_compares_json_values_and_counts_missing_results_as_failed():
    problem = BY_ID["pair-with-sum"]
    outputs = [json.dumps(problem.expected(args)) for args in problem.hidden]
    outputs[0] = "[ 0 , 1 ]"  # Wrong answer, whatever the spacing.
    submission = CodeSubmission(language="javascript", source="x",
                                results=[{"output": o} for o in outputs[:-1]])
    graded = judge.grade(problem, submission)
    assert [r["passed"] for r in graded["results"]] == [False] + [True] * (len(outputs) - 2) + [False]
    assert graded["results"][-1]["error"] == "not run"


def test_an_error_or_bad_json_fails_the_test():
    problem = BY_ID["reverse-words"]
    submission = CodeSubmission(language="python", source="x",
                                results=[{"output": None, "error": "NameError"}, {"output": "not json"}])
    assert judge.grade(problem, submission)["passed"] == 0


@pytest.mark.parametrize(("passed", "total", "score"), [(0, 5, 0), (1, 5, 1), (3, 5, 2), (5, 5, 3), (0, 0, 0)])
def test_correctness_score_from_the_tests(passed, total, score):
    assert score_from_tests(passed, total) == score


def test_practice_links_are_empty_when_codeforces_is_down(monkeypatch):
    def down(tag):
        raise OSError("offline")

    monkeypatch.setattr(codeforces, "fetch_problems", down)
    assert codeforces.practice_links(PROBLEMS[0], PROBLEMS[0].difficulty, "s") == []


def test_codeforces_answers_are_cached(monkeypatch):
    calls = []

    class Reply:
        def raise_for_status(self):
            pass

        def json(self):
            return {"status": "OK", "result": {"problems": [{"contestId": 1, "index": "A", "name": "N", "rating": 800}]}}

    monkeypatch.undo()  # Use the real fetch_problems, with a fake HTTP call.
    monkeypatch.setattr(codeforces._httpx, "get", lambda *a, **k: calls.append(a) or Reply())
    codeforces._cache.clear()
    assert codeforces.fetch_problems("dp") == codeforces.fetch_problems("dp")
    assert len(calls) == 1
