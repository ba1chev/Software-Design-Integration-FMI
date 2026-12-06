from collections.abc import Iterator

from sqlalchemy import Engine, text
from sqlalchemy.orm import Session, sessionmaker

from db.db_base import Base
from db.db_config import POSTGIS_SETUP, SCHEMA_UPDATES, VIEWS_SETUP
import db.db_models  # noqa: F401 - registers the models in Base.metadata


class Database:
    """Access point to the PostGIS database of the twin built around one SQLAlchemy
    engine. It enables PostGIS, creates the missing tables, adds the columns of later
    releases and recreates the views on startup, and hands out sessions without
    autoflush, either directly or as a FastAPI dependency that closes them."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine
        self._session_factory = sessionmaker(
            autocommit=False, autoflush=False, bind=engine
        )

    def init(self) -> None:
        with self._engine.connect() as connection:
            connection.execute(text(POSTGIS_SETUP))
            connection.commit()

        # Creates only the missing tables,
        # existing ones are left unchanged.
        Base.metadata.create_all(bind=self._engine)

        with self._engine.connect() as connection:
            for statement in (*SCHEMA_UPDATES, *VIEWS_SETUP):
                connection.execute(text(statement))
            connection.commit()

    def create_session(self) -> Session:
        return self._session_factory()

    def get_session(self) -> Iterator[Session]:
        session = self.create_session()
        # The session is closed even when
        # the request fails.
        try:
            yield session
        finally:
            session.close()
