"""Hybrid search: the embeddings adapter, meaning + keyword ranking, and the fall back to keywords."""

import json
import math
from dataclasses import dataclass, field

import httpx2 as httpx
import pytest
from sqlalchemy import select

from app.core import embeddings
from app.core.config import get_settings
from app.core.embeddings import EmbeddingError, OpenAICompatibleEmbedder, normalise
from app.core.llm import FakeLLM
from app.core.storage import FileStorage
from app.models import Base, Document, DocumentChunk, User
from app.models.enums import AuthProvider
from app.services import documents
from app.services.interview import _QUERY_VECTORS, _query_vector
from app.services.retrieval import hybrid, source_passages


class FakeServer:
    """Plays back a list of responses (or exceptions) and records each request body."""

    def __init__(self, *outcomes):
        self.outcomes = list(outcomes)
        self.bodies = []
        self.headers = []

    def __call__(self, request):
        self.bodies.append(json.loads(request.content))
        self.headers.append(request.headers)
        outcome = self.outcomes.pop(0)
        if callable(outcome):
            return outcome(self.bodies[-1])
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def vectors_for(body):
    """A reply with one vector per input, sent in reverse order (the adapter must sort by index)."""
    data = [{"index": i, "embedding": [float(i + 1), 0.0, 0.0]} for i in range(len(body["input"]))]
    return httpx.Response(200, json={"data": list(reversed(data))})


def make_embedder(server, **options):
    waits = []
    embedder = OpenAICompatibleEmbedder(
        base_url="https://example.test/v1/",
        model="test-embed",
        api_key="secret",
        transport=httpx.MockTransport(server),
        sleep=waits.append,
        **options,
    )
    return embedder, waits


# The adapter

def test_sends_the_model_texts_and_dimensions_and_returns_unit_vectors_in_order():
    server = FakeServer(vectors_for)
    embedder, _ = make_embedder(server, dimensions=768)

    vectors = embedder.embed(["one", "two"])

    assert server.bodies == [{"model": "test-embed", "input": ["one", "two"], "dimensions": 768}]
    assert server.headers[0]["authorization"] == "Bearer secret"
    assert vectors == [[1.0, 0.0, 0.0], [1.0, 0.0, 0.0]]


def test_dimensions_are_left_out_when_not_set():
    server = FakeServer(vectors_for)
    make_embedder(server)[0].embed(["one"])
    assert "dimensions" not in server.bodies[0]


def test_many_texts_are_sent_in_batches():
    server = FakeServer(vectors_for, vectors_for)
    vectors = make_embedder(server)[0].embed([f"text {i}" for i in range(embeddings.BATCH + 1)])
    assert [len(body["input"]) for body in server.bodies] == [embeddings.BATCH, 1]
    assert len(vectors) == embeddings.BATCH + 1


def test_rate_limits_are_retried_after_the_wait_the_provider_asks_for():
    server = FakeServer(httpx.Response(429, headers={"retry-after": "3"}), vectors_for)
    embedder, waits = make_embedder(server)
    assert len(embedder.embed(["one"])) == 1
    assert waits == [3.0]


def test_an_unreachable_provider_is_an_embedding_error():
    server = FakeServer(*[httpx.ConnectError("down")] * 2)
    embedder, _ = make_embedder(server, max_retries=1)
    with pytest.raises(EmbeddingError, match="could not be reached"):
        embedder.embed(["one"])


@pytest.mark.parametrize(
    ("response", "message"),
    [
        (httpx.Response(401, json={}), "rejected the API key"),
        (httpx.Response(400, text="bad model"), "HTTP 400"),
        (httpx.Response(200, json={"nothing": []}), "not a list of vectors"),
        (httpx.Response(200, json={"data": []}), "Expected 1 vectors"),
    ],
)
def test_a_bad_reply_is_an_embedding_error(response, message):
    with pytest.raises(EmbeddingError, match=message):
        make_embedder(FakeServer(response))[0].embed(["one"])


def test_normalise_gives_unit_length():
    assert math.isclose(sum(v * v for v in normalise([3.0, 4.0])), 1.0)
    assert normalise([0.0, 0.0]) == [0.0, 0.0]


def test_without_a_key_there_is_no_embedder(monkeypatch):
    monkeypatch.setenv("EMBEDDING_API_KEY", "")
    get_settings.cache_clear()
    embeddings.get_embedder.cache_clear()
    try:
        assert embeddings.get_embedder() is None
    finally:
        get_settings.cache_clear()
        embeddings.get_embedder.cache_clear()


def test_with_a_key_the_embedder_uses_the_settings(monkeypatch):
    monkeypatch.setenv("EMBEDDING_API_KEY", "k")
    monkeypatch.setenv("EMBEDDING_MODEL", "gemini-embedding-001")
    get_settings.cache_clear()
    embeddings.get_embedder.cache_clear()
    try:
        embedder = embeddings.get_embedder()
        assert embedder.model == "gemini-embedding-001"
        assert embedder.base_url == "https://generativelanguage.googleapis.com/v1beta/openai"
    finally:
        get_settings.cache_clear()
        embeddings.get_embedder.cache_clear()


# Hybrid ranking

CONCEPTS = {
    "car": 0, "automobile": 0, "vehicle": 0,
    "overfitting": 1, "memorises": 1, "memorize": 1,
    "recipe": 2, "bake": 2,
}


class ConceptEmbedder:
    """Words with the same meaning share a dimension, so meaning matches without shared words."""

    model = "concepts"

    def __init__(self, fail=False):
        self.fail = fail
        self.calls = 0

    def embed(self, texts):
        self.calls += 1
        if self.fail:
            raise EmbeddingError("down")
        out = []
        for text in texts:
            vector = [0.0, 0.0, 0.0, 0.1]
            for word in text.lower().replace(".", " ").replace(",", " ").split():
                if word in CONCEPTS:
                    vector[CONCEPTS[word]] += 1.0
            out.append(normalise(vector))
        return out


@dataclass(eq=False)
class Chunk:
    text: str
    embedding: list[float] | None = None
    embedding_model: str | None = None
    id: int = field(default=0)


def embedded(*texts, model="concepts"):
    vectors = ConceptEmbedder().embed(texts)
    return [Chunk(text, vector, model) for text, vector in zip(texts, vectors)]


MEMORY, CARS, BAKING = embedded(
    "A network that memorises its training examples does badly on new data.",
    "An automobile needs fuel and regular servicing to keep running.",
    "To bake bread, follow the recipe and let the dough rise.",
)


def test_meaning_finds_a_passage_that_shares_no_words_with_the_query():
    query = "overfitting"
    [query_vector] = ConceptEmbedder().embed([query])

    keyword_only = hybrid(query, [CARS, MEMORY, BAKING])
    both = hybrid(query, [CARS, MEMORY, BAKING], query_vector, "concepts")

    assert all(score == 0 for _, score in keyword_only)
    assert both[0][0] is MEMORY


def test_chunks_from_another_model_fall_back_to_keywords():
    [query_vector] = ConceptEmbedder().embed(["overfitting"])
    other = embedded(MEMORY.text, CARS.text, model="old-model")
    assert hybrid("overfitting", other, query_vector, "concepts") == hybrid("overfitting", other)


def test_without_mapped_chunks_a_large_document_still_finds_the_passage_by_meaning():
    filler = [Chunk("Unrelated padding text about history and geography. " * 20, *ConceptEmbedder().embed(["x"]), "concepts")
              for _ in range(12)]
    everything = [*filler[:6], MEMORY, *filler[6:]]
    [query_vector] = ConceptEmbedder().embed(["overfitting"])

    chosen = source_passages("overfitting", [], everything, budget_tokens=200,
                             query_vector=query_vector, model="concepts")

    assert MEMORY in chosen


# Wiring: documents are embedded when processed; questions embed their search text

def process_a_document(db_engine, db_session, tmp_path):
    Base.metadata.create_all(db_engine)
    user = User(auth_provider=AuthProvider.GOOGLE, provider_user_id="1", display_name="Ada")
    db_session.add(user)
    db_session.commit()
    storage = FileStorage(tmp_path)
    text = "An automobile needs fuel. " * 50 + "A network that memorises examples overfits. " * 50
    document = documents.upload(db_session, user, storage, "notes.txt", text.encode(), 10 * 2**20)
    llm = FakeLLM()
    llm.queue_for("map_topics", json.dumps({"summary": "Notes.", "topics": [
        {"name": "Overfitting", "summary": "Memorising examples.", "chunk_ids": []}]}))
    documents.process(db_session, document, storage, llm)
    return db_session.scalar(select(Document))


def test_processing_stores_a_vector_for_every_chunk(db_engine, db_session, tmp_path, monkeypatch):
    monkeypatch.setattr(embeddings, "get_embedder", lambda: ConceptEmbedder())

    document = process_a_document(db_engine, db_session, tmp_path)

    chunks = db_session.scalars(select(DocumentChunk)).all()
    assert chunks and all(c.embedding and c.embedding_model == "concepts" for c in chunks)
    assert document.summary_json["search"] == "hybrid"


def test_a_failing_embedder_leaves_the_document_searchable_by_keywords(db_engine, db_session, tmp_path, monkeypatch):
    monkeypatch.setattr(embeddings, "get_embedder", lambda: ConceptEmbedder(fail=True))

    document = process_a_document(db_engine, db_session, tmp_path)

    assert document.status.value == "READY"
    assert all(c.embedding is None for c in db_session.scalars(select(DocumentChunk)))
    assert document.summary_json["search"] == "keywords"


def test_without_an_embedder_the_document_is_searched_by_keywords(db_engine, db_session, tmp_path, monkeypatch):
    monkeypatch.setattr(embeddings, "get_embedder", lambda: None)
    document = process_a_document(db_engine, db_session, tmp_path)
    assert document.summary_json["search"] == "keywords"


def test_the_search_text_is_embedded_once_and_reused(monkeypatch):
    embedder = ConceptEmbedder()
    monkeypatch.setattr(embeddings, "get_embedder", lambda: embedder)
    _QUERY_VECTORS.clear()

    first = _query_vector("overfitting memorises", [MEMORY, CARS])
    second = _query_vector("overfitting memorises", [MEMORY, CARS])

    assert first == second and first[1] == "concepts"
    assert embedder.calls == 1


def test_the_search_text_is_not_embedded_for_chunks_without_vectors(monkeypatch):
    embedder = ConceptEmbedder()
    monkeypatch.setattr(embeddings, "get_embedder", lambda: embedder)
    _QUERY_VECTORS.clear()
    assert _query_vector("overfitting", [Chunk("no vector")]) == (None, None)
    assert embedder.calls == 0


def test_a_failing_search_embedding_falls_back_to_keywords(monkeypatch):
    monkeypatch.setattr(embeddings, "get_embedder", lambda: ConceptEmbedder(fail=True))
    _QUERY_VECTORS.clear()
    assert _query_vector("overfitting", [MEMORY]) == (None, None)
