from dataclasses import dataclass

from app.plan.plan_estimate import PlanEstimate


@dataclass(frozen=True)
class PlanOutcome:
    """Simulated outcome of one scenario over its horizon: the number of accidents,
    comparable with the forecast of K4, and the resident-hours without heating of K1.
    The duration and the accuracy of the risk (K2, K3) do not depend on the scenario,
    so they are reported by the models instead."""

    accidents: PlanEstimate
    k1: PlanEstimate
