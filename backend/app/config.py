"""Centralised settings loaded from environment / .env file."""

from __future__ import annotations

from functools import lru_cache
from secrets import token_urlsafe
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "atomcamp-smart-lms"
    environment: str = "development"

    database_url: str = f"sqlite:///{(BACKEND_ROOT / 'data' / 'lms.db').as_posix()}"

    jwt_secret: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24

    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    elevenlabs_api_key: str = ""
    elevenlabs_voice_id: str = "EXAVITQu4vr4xnSDxMaL"

    chroma_dir: str = str(BACKEND_ROOT / "data" / "chroma")
    embed_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Comma-separated list in .env (pydantic-settings JSON-decodes List[str] and breaks on plain URLs).
    cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173",
    )

    @property
    def demo_mode(self) -> bool:
        return self.environment.lower() == "development"

    @model_validator(mode="after")
    def validate_secret(self):
        # Local demo may use a fresh, per-process key; other environments
        # must provide an explicit strong key. Never ship a shared signing key.
        if not self.jwt_secret and self.demo_mode:
            self.jwt_secret = token_urlsafe(48)
        elif len(self.jwt_secret) < 32:
            raise ValueError("JWT_SECRET must be at least 32 characters")
        return self

    @property
    def has_gemini(self) -> bool:
        return bool(self.gemini_api_key.strip())

    @property
    def has_groq(self) -> bool:
        return bool(self.groq_api_key.strip())

    @property
    def has_elevenlabs(self) -> bool:
        return bool(self.elevenlabs_api_key.strip())

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
