from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import Column, DateTime, Integer, String

from db.db_base import Base


class ModelRun(Base):
    """One training run of a model of the twin with its evaluation, kept as history.
    The metrics hold the indicator the model is judged by, such as K3 for the risk
    model, together with the simple baselines it has to beat, so the dashboard can
    show whether a model is better than the rule it replaces."""

    __tablename__ = "model_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # "risk", "forecast" or "restoration"
    model = Column(String(20), nullable=False, index=True)
    trained_at = Column(DateTime(timezone=True), nullable=False, index=True)
    metrics = Column(JSONB, nullable=False)
    params = Column(JSONB, nullable=False)
