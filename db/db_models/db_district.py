from geoalchemy2 import Geometry
from sqlalchemy import Column, String

from db.db_base import Base
from db.db_models.db_models_config import SRID


class District(Base):
    """One of the 24 administrative districts of Sofia with its boundary, loaded from
    the Sofiaplan open data. The two-digit code is the same as the district code of
    the census addresses, so addresses and outages can be grouped by district without
    a spatial join."""

    __tablename__ = "districts"

    # Two-digit code, "01" Средец to "24" Банкя
    code = Column(String(2), primary_key=True)
    name = Column(String(100), nullable=False)
    geom = Column(Geometry("MULTIPOLYGON", srid=SRID), nullable=False)
