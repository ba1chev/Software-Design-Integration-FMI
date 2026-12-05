from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, String

from db.db_base import Base


class RiskScore(Base):
    """Latest breakdown risk of one cell from the risk model, replaced on every
    scoring. The percentile ranks the cell among all cells, which is what the K3
    indicator is measured on, and the factors hold the features that pushed the score
    up or down the most, so the map can explain every cell."""

    __tablename__ = "risk_scores"

    cell_id = Column(String(20), ForeignKey("risk_cells.id"), primary_key=True)
    scored_at = Column(DateTime(timezone=True), nullable=False)
    # Raw model score, comparable only within one run.
    score = Column(Float, nullable=False)
    # 0 to 100, higher is riskier.
    percentile = Column(Float, nullable=False)
    # Among the riskiest 20 % of cells (K3).
    top = Column(Boolean, nullable=False, index=True)
    factors = Column(JSONB, nullable=False)
    features = Column(JSONB, nullable=False)
