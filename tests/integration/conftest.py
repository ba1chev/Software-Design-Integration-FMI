import os
from datetime import UTC, datetime, timedelta

import pytest
from shapely.geometry import MultiPolygon, Point, box
from geoalchemy2.shape import from_shape
from sqlalchemy import create_engine, text

from db import Database
from db.db_base import Base
from app.harmonise import HarmoniseWriter
from db.db_models import Address, District, Outage

# A throwaway PostGIS, such as the CI service or
# docker run -p 127.0.0.1:5434:5432 imresamu/postgis.
DATABASE_URL = os.environ.get("TEST_DATABASE_URL")


def pytest_collection_modifyitems(items):
    for item in items:
        if "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
            if not DATABASE_URL:
                item.add_marker(pytest.mark.skip(reason="TEST_DATABASE_URL is not set"))


@pytest.fixture(scope="session")
def database():
    engine = create_engine(DATABASE_URL)
    database = Database(engine)
    database.init()
    yield database
    engine.dispose()


@pytest.fixture
def session(database):
    session = database.create_session()
    yield session
    session.rollback()
    # Every test starts from empty tables.
    names = ", ".join(table.name for table in Base.metadata.sorted_tables)
    session.execute(text(f"TRUNCATE {names} CASCADE"))
    session.commit()
    session.close()


def square(x: float, y: float, size: float = 0.01):
    return from_shape(MultiPolygon([box(x, y, x + size, y + size)]), srid=4326)


@pytest.fixture
def city(session):
    """Two districts, a building in each and four outages, one in every state, the
    last poll an hour ago."""
    now = datetime.now(UTC)
    poll = now - timedelta(hours=1)
    writer = HarmoniseWriter(session)
    writer.upsert(District, [
        {"code": "01", "name": "Средец", "geom": square(23.30, 42.68, 0.1)},
        {"code": "02", "name": "Красно село", "geom": square(23.40, 42.68, 0.1)}
    ])
    writer.upsert(Address, [
        # Half of the dwellings on district heating.
        {"id": 1, "district_code": "01", "residents": 100, "dwellings": 40,
         "heated_dwellings": 20, "built_year": 1965,
         "geom": from_shape(Point(23.305, 42.685), srid=4326)},
        {"id": 2, "district_code": "02", "residents": 50, "dwellings": 10,
         "heated_dwellings": None, "built_year": 1990,
         "geom": from_shape(Point(23.405, 42.685), srid=4326)}
    ])

    def outage(id: str, kind: str, starts: timedelta, until: timedelta,
            last_seen: datetime, geom) -> dict:
        return {
            "id": id, "kind": kind, "starts_at": now + starts,
            "expected_until": now + until, "first_seen_at": now - timedelta(days=1),
            "last_seen_at": last_seen, "geom": geom
        }

    writer.upsert(Outage, [
        outage("active", "accident", -timedelta(hours=2), timedelta(hours=5), poll,
            square(23.30, 42.68)),
        outage("overdue", "repairs", -timedelta(days=1), -timedelta(hours=3), poll,
            square(23.40, 42.68)),
        outage("published", "repairs", timedelta(days=1), timedelta(days=2), poll,
            square(23.50, 42.68)),
        outage("restored", "accident", -timedelta(days=1), timedelta(hours=1),
            poll - timedelta(minutes=15), square(23.30, 42.68))
    ])
    return now
