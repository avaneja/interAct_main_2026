import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
DEV_SESSION_SECRET = "development-only-session-secret-do-not-use-in-production"
# INTERACT_ENV_FILE names another settings file; set it to "" to read none.
# The tests do that, so a developer's own backend/.env never changes them.
ENV_FILE = os.environ.get("INTERACT_ENV_FILE", str(BACKEND_DIR / ".env")) or None


class Settings(BaseSettings):
    """Backend configuration, read from environment variables and backend/.env.

    Environment variables take precedence over the .env file. Unknown keys in
    the .env file are rejected so a misspelled setting fails loudly.
    """

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="forbid",
    )

    app_env: Literal["development", "test", "production"] = "development"
    database_url: str = "postgresql+psycopg://interact:interact@localhost:5432/interact"
    llm_provider: Literal["fake", "openai_compatible"] = "fake"
    llm_base_url: str = "http://localhost:11434/v1"
    llm_model: str = "interact-llama3.1:8b"
    # Optional: a different model per kind of work (empty means LLM_MODEL). Hosted free plans
    # limit tokens per minute per model, so spreading the work multiplies the budget.
    llm_model_conversation: str = ""  # The interviewer's replies, warm-up, closing, clarification chat.
    llm_model_questions: str = ""  # Writing questions, style checks, suggested subtopics.
    llm_model_grading: str = ""  # Scoring answers at the end.
    llm_model_documents: str = ""  # Topic maps of uploaded documents.
    llm_api_key: SecretStr = SecretStr("ollama")
    llm_timeout_seconds: float = Field(default=60.0, gt=0, le=600)
    llm_max_retries: int = Field(default=2, ge=0, le=5)
    llm_temperature: float = Field(default=0.2, ge=0, le=2)
    style_check: Literal["rules", "rules_and_llm"] = "rules_and_llm"
    # Reasoning models (such as gpt-oss) think before answering, and those tokens count
    # against a provider's tokens-per-minute limit. "low" keeps them small; empty sends nothing.
    llm_reasoning_effort: Literal["", "low", "medium", "high"] = ""
    # Embeddings for hybrid document search (meaning + keywords). Optional: with no key,
    # search uses keywords (BM25) only. Any OpenAI-compatible /embeddings API works;
    # the default is Google Gemini's.
    embedding_api_key: SecretStr = SecretStr("")
    embedding_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai"
    embedding_model: str = "gemini-embedding-001"
    # Vector length asked of the provider (0 = its default); 768 keeps storage small.
    embedding_dimensions: int = Field(default=768, ge=0, le=4096)
    # Document text per question, in tokens. Hosted free plans limit tokens per minute
    # (Groq: 8,000), so a deployment can send less than a local model can take.
    document_source_tokens: int = Field(default=2500, ge=300, le=20000)
    # Uploaded documents (Model B). Kept outside anything served to the browser.
    upload_dir: Path = BACKEND_DIR / "uploads"
    max_upload_mb: int = Field(default=20, ge=1, le=100)
    # The built frontend (frontend/dist). When set, the backend also serves the web app, so
    # one service hosts everything on one address. Empty in development (Vite serves it).
    frontend_dist: Path | None = None
    # Uploads are deleted this many days after upload, unless an unfinished interview uses them.
    document_retention_days: int = Field(default=30, ge=1, le=365)

    @field_validator("frontend_dist", mode="before")
    @classmethod
    def no_frontend_when_empty(cls, value: object) -> object:
        return None if value in ("", None) else value

    @field_validator("database_url", mode="before")
    @classmethod
    def use_the_psycopg_driver(cls, value: object) -> object:
        """Hosted databases such as Neon give postgres:// or postgresql:// URLs; SQLAlchemy needs the driver named."""
        if isinstance(value, str):
            for prefix in ("postgres://", "postgresql://"):
                if value.startswith(prefix):
                    return "postgresql+psycopg://" + value[len(prefix):]
        return value

    @field_validator("upload_dir", mode="before")
    @classmethod
    def default_upload_dir(cls, value: object) -> object:
        return BACKEND_DIR / "uploads" if value in ("", None) else value
    # Where people open the app. OAuth providers send users back to
    # {public_url}/api/v1/auth/{provider}/callback, so it must match the
    # callback registered with each provider.
    public_url: str = "http://localhost:5173"
    # OAuth apps. A provider is offered only when both its values are set.
    # Secrets stay on the server: they never reach the browser or the logs.
    google_client_id: str = ""
    google_client_secret: SecretStr = SecretStr("")
    github_client_id: str = ""
    github_client_secret: SecretStr = SecretStr("")

    # Signs the session cookie. Required in production; development uses a
    # fixed placeholder so the app runs without setup.
    session_secret: SecretStr = SecretStr("")
    session_max_age_days: int = Field(default=14, ge=1, le=90)

    @field_validator("session_secret")
    @classmethod
    def default_session_secret(cls, value: SecretStr) -> SecretStr:
        return value if value.get_secret_value() else SecretStr(DEV_SESSION_SECRET)

    @model_validator(mode="after")
    def require_real_secret_in_production(self) -> "Settings":
        secret = self.session_secret.get_secret_value()
        if self.app_env == "production" and (secret == DEV_SESSION_SECRET or len(secret) < 32):
            raise ValueError("SESSION_SECRET must be a random value of at least 32 characters in production")
        if self.app_env == "production" and not self.public_url.startswith("https://"):
            raise ValueError("PUBLIC_URL must be the https:// address of the deployed app in production")
        if self.app_env == "production" and self.llm_provider == "fake":
            raise ValueError("LLM_PROVIDER must be openai_compatible in production: the fake model only serves tests")
        return self

    # Development-only sign-in as a local test user, for working without OAuth
    # apps. Production always refuses it, whatever this says.
    dev_login: bool = True

    def dev_login_allowed(self) -> bool:
        return self.dev_login and self.app_env == "development"

    def oauth_providers(self) -> list[str]:
        """The sign-in providers whose OAuth app is configured."""
        configured = []
        if self.google_client_id and self.google_client_secret.get_secret_value():
            configured.append("google")
        if self.github_client_id and self.github_client_secret.get_secret_value():
            configured.append("github")
        return configured


@lru_cache
def get_settings() -> Settings:
    return Settings()
