import os

# Before the app is imported: tests use the built-in defaults, never backend/.env.
os.environ["INTERACT_ENV_FILE"] = ""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.server.database import get_db
from app.core.llm import FakeLLM, get_llm
from app.server.main import app
from app.models import Base


@pytest.fixture(autouse=True)
def no_codeforces(monkeypatch):
    """Tests never call the Codeforces API: practice links come from this fixed list."""
    from app.coding import codeforces

    problems = [
        {"contestId": 1000 + i, "index": "A", "name": f"Practice {i}", "rating": rating, "tags": ["dp"]}
        for i, rating in enumerate([800, 900, 1000, 1200, 1300, 1400, 1600, 1700, 1800, 2400])
    ]
    monkeypatch.setattr(codeforces, "fetch_problems", lambda tag: problems)


@pytest.fixture
def db_engine():
    """A fresh in-memory SQLite database for each test.

    StaticPool keeps one shared connection, so the database survives across
    threads such as FastAPI's TestClient. SQLite ignores foreign keys unless
    asked, so they are switched on to match PostgreSQL.
    """
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    yield engine
    engine.dispose()


@pytest.fixture
def db_session(db_engine):
    with Session(db_engine) as session:
        yield session


@pytest.fixture
def fake_llm():
    return FakeLLM()


@pytest.fixture
def anonymous_client(db_engine, fake_llm):
    """The real app on a fresh in-memory database, with FakeLLM as the model. Not signed in."""
    Base.metadata.create_all(db_engine)

    def test_db():
        with Session(db_engine) as session:
            yield session

    app.dependency_overrides[get_db] = test_db
    app.dependency_overrides[get_llm] = lambda: fake_llm
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def client(anonymous_client):
    """The same app, signed in as the local test user."""
    assert anonymous_client.post("/api/v1/auth/dev/login").status_code == 204
    return anonymous_client
