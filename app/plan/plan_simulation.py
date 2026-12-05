from dataclasses import dataclass

from app.plan.plan_impact import PlanImpact
from app.plan.plan_outcome import PlanOutcome
from app.plan.plan_scenario import PlanScenario


@dataclass(frozen=True)
class PlanSimulation:
    """Result of a what-if scenario next to the base it is compared with, both from
    the same Monte Carlo runs. It repeats the scenario and the assumptions behind the
    numbers, the accident rate, the cold multiplier and the cost of an accident, so
    the comparison can be read and exported on its own."""

    scenario: PlanScenario
    base: PlanOutcome
    result: PlanOutcome
    replaced_km: float
    cold_multiplier: float
    impact: PlanImpact
