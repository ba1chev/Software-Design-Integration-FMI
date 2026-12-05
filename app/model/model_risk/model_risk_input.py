from pathlib import Path
from datetime import datetime
from dataclasses import dataclass

from app.model.model_risk.model_risk_config import EVALUATION_CUTOFF


@dataclass(frozen=True)
class ModelRiskInput:
    """Immutable options for one run of the risk model: the moment it is run for, the
    start of the held-out window of the K3 evaluation and the folder where the trained
    model is saved. The moment is a parameter rather than the clock, so a run can be
    repeated as of any past date."""

    now: datetime
    model_dir: Path
    cutoff: str = EVALUATION_CUTOFF
