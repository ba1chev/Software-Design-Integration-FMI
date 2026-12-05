from geoalchemy2 import Geometry
from sqlalchemy import Column, Float, String

from db.db_base import Base
from db.db_models.db_models_config import SRID


class NetworkSegment(Base):
    """Section of the district heating network from the 2009 master plan of Sofia,
    loaded from the Sofiaplan open data. It is the coarsest public picture of the
    network: trunk pipelines only, without diameters or laying years, which is why
    the risk model also relies on the buildings around a segment."""

    __tablename__ = "network_segments"

    # Source UUID of the segment in the dataset.
    id = Column(String(36), primary_key=True)
    # "hot_water", "steam" or "planned"
    kind = Column(String(20), nullable=False, index=True)
    length_m = Column(Float, nullable=False)
    geom = Column(Geometry("MULTILINESTRING", srid=SRID), nullable=False)
