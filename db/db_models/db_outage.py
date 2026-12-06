from geoalchemy2 import Geometry
from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from db.db_base import Base
from db.db_models.db_models_config import SRID


class Outage(Base):
    """Breakdown, repair or affected heat supply zone published on the toplo.bg map,
    rebuilt from the collector snapshots. The first and last poll that saw the record
    give its life cycle, because the site removes a record when the heating is back
    and keeps no history of its own."""

    __tablename__ = "outages"

    # Stable ContentItemId of the record.
    id = Column(String(40), primary_key=True)
    # "accident", "repairs", "disrupted_heat_supply_zone"
    # or "no_heat_supply_zone"
    kind = Column(String(40), nullable=False, index=True)
    # Raw status code of the site, kept for analysis.
    status = Column(Integer, nullable=True)
    name = Column(String(200), nullable=True)
    region = Column(String(100), nullable=True, index=True)
    addresses = Column(Text, nullable=True)
    # Planned only when the site marks it as local.
    locally = Column(Boolean, nullable=True)
    starts_at = Column(DateTime(timezone=True), nullable=True)
    # Restoration time announced by the operator.
    expected_until = Column(DateTime(timezone=True), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    first_seen_at = Column(DateTime(timezone=True), nullable=False)
    last_seen_at = Column(DateTime(timezone=True), nullable=False, index=True)
    # First poll without the record: the heating was
    # back between the last sighting and this poll.
    gone_at = Column(DateTime(timezone=True), nullable=True)
    geom = Column(Geometry("MULTIPOLYGON", srid=SRID), nullable=True)
