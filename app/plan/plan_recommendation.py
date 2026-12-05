from dataclasses import dataclass

from app.plan.plan_impact import PlanImpact
from app.plan.plan_piece_output import PlanPieceOutput


@dataclass(frozen=True)
class PlanRecommendation:
    """Pieces to replace within a budget in kilometres, next to the plan that replaces
    the pipes under the oldest buildings for the same length. Both plans are measured
    in expected resident-hours without heating per year (K1), which is how the target
    of K1 compares the recommendation with the rule of thumb it replaces."""

    budget_km: float
    # Expected K1 per year without replacement.
    base_k1: float
    recommended: list[PlanPieceOutput]
    recommended_km: float
    avoided_recommended: float
    age: list[PlanPieceOutput]
    age_km: float
    avoided_age: float
    impact: PlanImpact
