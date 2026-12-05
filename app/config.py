from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings read from environment variables and the .env file, with
    get_settings returning one cached instance. The default database URL points at the
    PostGIS container of docker-compose.yml, and debug mode logs every SQL statement
    of the engine."""

    # Values missing from the environment are
    # read from the .env file instead.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "postgresql+psycopg://twin:twin@localhost:5433/twin"
    debug: bool = False


# Cached, so the environment and the .env
# file are read only once per process.
@lru_cache
def get_settings() -> Settings:
    return Settings()
