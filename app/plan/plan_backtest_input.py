from datetime import datetime
from dataclasses import dataclass

from app.plan.plan_config import BACKTEST_BUDGETS_KM
from app.model.model_risk.model_risk_config import EVALUATION_CUTOFF


@dataclass(frozen=True)
class PlanBacktestInput:
    """Immutable options of the K1 backtest: the moment it is run for, the start of
    the held-out window shared with the K3 evaluation and the budgets in kilometres.
    Sharing the cutoff with the risk model means the plan is made from exactly what
    the evaluated risk model knew."""

    now: datetime
    cutoff: str = EVALUATION_CUTOFF
    budgets_km: tuple[float, ...] = BACKTEST_BUDGETS_KM
