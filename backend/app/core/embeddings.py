"""Embeddings: text turned into vectors, so passages can be matched by meaning, not only by words.

Used for hybrid search over a document's chunks (see services/retrieval.py). The
adapter speaks the OpenAI-compatible `/embeddings` API, which Google Gemini
offers (the default) as do other providers, so switching is a settings change.

Embeddings are optional: with no EMBEDDING_API_KEY, `get_embedder()` returns
None and retrieval uses BM25 alone, exactly as before. A failing embeddings
call never fails a document or a question; it only falls back to keywords.
"""

import math
import time
from collections.abc import Callable, Sequence
from functools import lru_cache
from typing import Protocol

import httpx2 as httpx

from app.core.config import get_settings

RETRYABLE_STATUS = {429, 500, 502, 503, 504}
BATCH = 64


class EmbeddingError(Exception):
    """The provider could not embed the text (unreachable, refused, wrong reply)."""


class Embedder(Protocol):
    model: str

    def embed(self, texts: Sequence[str]) -> list[list[float]]: ...


def normalise(vector: Sequence[float]) -> list[float]:
    """The vector scaled to length 1, so a dot product is the cosine similarity."""
    length = math.sqrt(sum(value * value for value in vector))
    return [value / length for value in vector] if length else list(vector)


class OpenAICompatibleEmbedder:
    """POST {base_url}/embeddings with a batch of texts; vectors come back normalised, in input order."""

    def __init__(
        self,
        *,
        base_url: str,
        model: str,
        api_key: str,
        dimensions: int = 0,
        timeout_seconds: float = 30.0,
        max_retries: int = 3,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._api_key = api_key
        self._dimensions = dimensions
        self._timeout = httpx.Timeout(timeout_seconds, connect=min(5.0, timeout_seconds))
        self._max_retries = max_retries
        self._transport = transport
        self._sleep = sleep

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        with httpx.Client(base_url=self.base_url, timeout=self._timeout, transport=self._transport) as client:
            for start in range(0, len(texts), BATCH):
                vectors.extend(self._batch(client, list(texts[start : start + BATCH])))
        return vectors

    def _batch(self, client: httpx.Client, texts: list[str]) -> list[list[float]]:
        body: dict = {"model": self.model, "input": texts}
        if self._dimensions:
            body["dimensions"] = self._dimensions
        headers = {"Authorization": f"Bearer {self._api_key}"}
        for attempt in range(self._max_retries + 1):
            try:
                response = client.post("/embeddings", json=body, headers=headers)
            except httpx.HTTPError as error:
                if attempt == self._max_retries:
                    raise EmbeddingError(f"The embeddings provider could not be reached: {error}") from error
                self._sleep(2**attempt)
                continue
            if response.status_code in RETRYABLE_STATUS and attempt < self._max_retries:
                self._sleep(_retry_after(response) or 2**attempt)
                continue
            return self._parse(response, len(texts))
        raise EmbeddingError("The embeddings provider kept failing.")  # Not reached: the loop returns or raises.

    def _parse(self, response: httpx.Response, expected: int) -> list[list[float]]:
        if response.status_code in (401, 403):
            raise EmbeddingError("The embeddings provider rejected the API key (EMBEDDING_API_KEY).")
        if response.status_code != 200:
            raise EmbeddingError(f"The embeddings provider answered HTTP {response.status_code}: {response.text[:200]}")
        try:
            items = sorted(response.json()["data"], key=lambda item: item.get("index", 0))
            vectors = [normalise([float(value) for value in item["embedding"]]) for item in items]
        except (ValueError, KeyError, TypeError) as error:
            raise EmbeddingError("The embeddings provider sent a reply that is not a list of vectors.") from error
        if len(vectors) != expected or not all(vectors):
            raise EmbeddingError(f"Expected {expected} vectors, got {len(vectors)}.")
        return vectors


def _retry_after(response: httpx.Response) -> float | None:
    try:
        return min(float(response.headers.get("retry-after", "")), 30.0)
    except ValueError:
        return None


@lru_cache
def get_embedder() -> Embedder | None:
    """The configured embedder, or None when no EMBEDDING_API_KEY is set (keyword search only)."""
    settings = get_settings()
    key = settings.embedding_api_key.get_secret_value()
    if not key:
        return None
    return OpenAICompatibleEmbedder(
        base_url=settings.embedding_base_url,
        model=settings.embedding_model,
        api_key=key,
        dimensions=settings.embedding_dimensions,
    )
