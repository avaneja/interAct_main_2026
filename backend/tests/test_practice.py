"""Practice API: the problem bank outside an interview, with hidden tests checked on the server."""

import json

from app.coding.problems import BY_ID, PROBLEMS

API = "/api/v1/practice"


def test_practice_needs_sign_in(anonymous_client):
    assert anonymous_client.get(f"{API}/topics").status_code == 401


def test_topics_list_every_topic_with_counts_per_level(client):
    topics = client.get(f"{API}/topics").json()
    assert len(topics) == len({p.topic for p in PROBLEMS})
    trees = next(t for t in topics if t["topic"] == "trees")
    assert trees["name"] == "Trees" and all(n >= 5 for n in trees["counts"].values())


def test_problems_filter_by_topic_and_level(client):
    found = client.get(f"{API}/problems", params={"topic": "graphs", "difficulty": "advanced"}).json()
    assert found and all(p["topic"] == "graphs" and p["difficulty"] == "advanced" for p in found)
    assert len(client.get(f"{API}/problems").json()) == len(PROBLEMS)
    assert client.get(f"{API}/problems", params={"difficulty": "expert"}).status_code == 422


def test_a_problem_is_shown_without_its_hidden_answers(client):
    view = client.get(f"{API}/problems/lru-cache").json()
    assert view["kind"] == "design" and view["topic"] == "linked-list"
    problem = BY_ID["lru-cache"]
    assert view["hidden_inputs"] == [list(a) for a in problem.hidden]
    assert "expected" not in json.dumps(view["hidden_inputs"])
    assert client.get(f"{API}/problems/nope").status_code == 404


def test_check_grades_the_browser_results(client):
    problem = BY_ID["pair-with-sum"]
    outputs = [json.dumps(a) for a in problem.hidden_answers]
    outputs[0] = "[0, 0]"
    body = {"language": "python", "source": "def pair_with_sum(nums, target): ...", "results": [{"output": o} for o in outputs]}

    result = client.post(f"{API}/problems/pair-with-sum/check", json=body).json()

    assert result["total"] == len(problem.hidden) and result["passed"] == result["total"] - 1
    assert result["results"][0]["passed"] is False and all(r["passed"] for r in result["results"][1:])
