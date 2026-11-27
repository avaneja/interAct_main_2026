"""Similar practice problems on Codeforces, through its official public API.

Only names, ratings and links are used (problemset.problems gives no statements); the report links
out to Codeforces for the problem itself. A failing or slow API only means no links.
"""

import logging
import time
from typing import Any

import httpx2 as _httpx

from app.coding.problems import Problem, hash_key
from app.models.enums import Difficulty

logger = logging.getLogger(__name__)

API = "https://codeforces.com/api/problemset.problems"
CACHE_SECONDS = 24 * 3600
TIMEOUT_SECONDS = 4.0

# Our tags in Codeforces' vocabulary.
TAGS = {
    "arrays": "implementation", "strings": "strings", "hashing": "hashing", "two pointers": "two pointers",
    "sliding window": "two pointers", "sorting": "sortings", "intervals": "sortings", "stack": "data structures",
    "heap": "data structures", "binary search": "binary search", "math": "math", "greedy": "greedy",
    "dynamic programming": "dp", "graphs": "graphs", "matrix": "implementation", "bit manipulation": "bitmasks",
}
RATINGS = {
    Difficulty.BEGINNER: (800, 1100),
    Difficulty.INTERMEDIATE: (1200, 1500),
    Difficulty.ADVANCED: (1600, 1900),
}

_cache: dict[str, tuple[float, list[dict[str, Any]]]] = {}


def fetch_problems(tag: str) -> list[dict[str, Any]]:
    """Codeforces problems with this tag (cached for a day). Raises on any failure."""
    cached = _cache.get(tag)
    if cached and time.monotonic() - cached[0] < CACHE_SECONDS:
        return cached[1]
    response = _httpx.get(API, params={"tags": tag}, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    body = response.json()
    if body.get("status") != "OK":
        raise ValueError(f"Codeforces answered {body.get('status')}")
    problems = body["result"]["problems"]
    _cache[tag] = (time.monotonic(), problems)
    return problems


def practice_links(problem: Problem, difficulty: Difficulty, seed: str, count: int = 3) -> list[dict[str, Any]]:
    """Up to `count` Codeforces problems on the same main topic, at a matching rating. [] on any failure."""
    tag = next((TAGS[t] for t in problem.tags if t in TAGS), "implementation")
    low, high = RATINGS[difficulty]
    try:
        candidates = [
            p for p in fetch_problems(tag)
            if low <= p.get("rating", 0) <= high and "contestId" in p and "index" in p and p.get("name")
        ]
    except Exception:  # noqa: BLE001 - any network or format problem just means no links.
        logger.info("Codeforces practice links unavailable for %s", tag, exc_info=True)
        return []
    candidates.sort(key=lambda p: hash_key(seed, problem.id, str(p["contestId"]), p["index"]))
    return [
        {
            "name": p["name"],
            "rating": p["rating"],
            "url": f"https://codeforces.com/problemset/problem/{p['contestId']}/{p['index']}",
        }
        for p in candidates[:count]
    ]
