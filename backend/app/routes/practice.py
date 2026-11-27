"""Practice API: browse the coding problem bank and check a solution against its hidden tests, outside
any interview. Nothing is stored; the code runs in the browser and only its outputs are sent."""

from typing import Any, Literal

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.coding import judge
from app.coding.problems import BY_ID, LEVELS, PROBLEMS
from app.routes.deps import CurrentUser
from app.schemas import CodeSubmission

router = APIRouter(prefix="/api/v1/practice", tags=["practice"])

Level = Literal["beginner", "intermediate", "advanced"]


class TopicView(BaseModel):
    topic: str
    name: str
    counts: dict[str, int]


class ProblemSummary(BaseModel):
    id: str
    title: str
    topic: str
    difficulty: str
    tags: list[str]


class TestVerdict(BaseModel):
    passed: bool
    error: str | None
    ms: float | None


class CheckResult(BaseModel):
    passed: int
    total: int
    results: list[TestVerdict]


def _name(topic: str) -> str:
    return {"dynamic-programming": "Dynamic programming", "bit-manipulation": "Bit manipulation", "math": "Maths"}.get(
        topic, topic.replace("-", " ").capitalize()
    )


@router.get("/topics")
def topics(user: CurrentUser) -> list[TopicView]:
    names = sorted({p.topic for p in PROBLEMS})
    return [
        TopicView(
            topic=t,
            name=_name(t),
            counts={level.value: sum(p.topic == t and p.difficulty is level for p in PROBLEMS) for level in LEVELS},
        )
        for t in names
    ]


@router.get("/problems")
def problems(user: CurrentUser, topic: str | None = None, difficulty: Level | None = None) -> list[ProblemSummary]:
    chosen = [p for p in PROBLEMS if (topic is None or p.topic == topic) and (difficulty is None or p.difficulty.value == difficulty)]
    chosen.sort(key=lambda p: (p.topic, LEVELS.index(p.difficulty), p.title))
    return [ProblemSummary(id=p.id, title=p.title, topic=p.topic, difficulty=p.difficulty.value, tags=list(p.tags)) for p in chosen]


def _problem(problem_id: str):
    problem = BY_ID.get(problem_id)
    if problem is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "There is no such problem.")
    return problem


@router.get("/problems/{problem_id}")
def problem(problem_id: str, user: CurrentUser) -> dict[str, Any]:
    return {**judge.problem_view(_problem(problem_id)), "topic": _problem(problem_id).topic}


@router.post("/problems/{problem_id}/check")
def check(problem_id: str, body: CodeSubmission, user: CurrentUser) -> CheckResult:
    graded = judge.grade(_problem(problem_id), body)
    return CheckResult(
        passed=graded["passed"],
        total=graded["total"],
        results=[TestVerdict(**r) for r in graded["results"]],
    )
