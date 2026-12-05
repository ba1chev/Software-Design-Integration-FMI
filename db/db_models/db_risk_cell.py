from geoalchemy2 import Geometry
from sqlalchemy import Column, Integer, String

from db.db_base import Base
from db.db_models.db_models_config import SRID


class RiskCell(Base):
    """Square cell of 500 m over the parts of Sofia with district heating, the spatial
    unit of the risk model. Only cells with at least one dwelling on district heating
    exist, and the column and row in the metric grid let addresses and outages be
    assigned to a cell by arithmetic instead of a spatial join."""

    __tablename__ = "risk_cells"

    # "<column>_<row>" in the metric grid.
    id = Column(String(20), primary_key=True)
    column = Column(Integer, nullable=False)
    row = Column(Integer, nullable=False)
    geom = Column(Geometry("POLYGON", srid=SRID), nullable=False)
