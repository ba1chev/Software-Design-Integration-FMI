from functools import lru_cache

from sqlalchemy import create_engine

from db import Database
from app.config import get_settings
from db.db_config import POOL_PRE_PING


# Cached, so the whole process shares
# one engine and its connection pool.
@lru_cache
def build_database() -> Database:
    settings = get_settings()
    # SQL statements are logged in debug mode.
    engine = create_engine(
        settings.database_url, echo=settings.debug, pool_pre_ping=POOL_PRE_PING
    )
    return Database(engine)
