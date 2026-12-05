from typing import Literal
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings read from environment variables and the .env file, with
    get_settings returning one cached instance. The default database URL points at the
    PostGIS container of docker-compose.yml, debug mode logs every SQL statement of
    the engine, and the assistant settings name the local model and the API it calls."""

    # Values missing from the environment are
    # read from the .env file instead.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "postgresql+psycopg://twin:twin@localhost:5433/twin"
    debug: bool = False
    # The assistant reads the twin through its own
    # public API, with the model chosen at startup:
    # a local Ollama model or Claude on Bedrock.
    api_url: str = "http://127.0.0.1:8000"
    assistant_provider: Literal["ollama", "bedrock"] = "ollama"
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3:14b"
    # EU inference profiles keep the requests in EU
    # regions; Bedrock needs a profile, not a bare id.
    bedrock_model: str = "eu.anthropic.claude-sonnet-5-5"
    # Asked again when the main model declines.
    bedrock_fallback_model: str = "eu.anthropic.claude-sonnet-5"
    # Unset means the AWS defaults (environment and
    # ~/.aws), as with the AWS CLI.
    aws_region: str | None = None
    aws_profile: str | None = None


# Cached, so the environment and the .env
# file are read only once per process.
@lru_cache
def get_settings() -> Settings:
    return Settings()
