from geoalchemy2 import Geometry
from sqlalchemy import Column, Float, ForeignKey, String

from db.db_base import Base
from db.db_models.db_models_config import SRID


class PlanPiece(Base):
    """Part of one network segment that lies inside one risk cell, the unit that the
    recommendations and the what-if scenarios replace. Cutting the segments at the
    cell borders ties every metre of pipe to the risk of the cell around it, so long
    trunk lines are not judged by one average over several districts."""

    __tablename__ = "plan_pieces"

    # "<segment id>:<cell id>"
    id = Column(String(60), primary_key=True)
    segment_id = Column(String(36), ForeignKey("network_segments.id"), nullable=False)
    cell_id = Column(
        String(20), ForeignKey("risk_cells.id"), nullable=False, index=True
    )
    # "hot_water" or "steam"
    kind = Column(String(20), nullable=False)
    length_m = Column(Float, nullable=False)
    geom = Column(Geometry("MULTILINESTRING", srid=SRID), nullable=False)
