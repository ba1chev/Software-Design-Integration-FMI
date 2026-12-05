import numpy as np

from app.plan.plan_data import PlanData
from app.plan.plan_model import PlanModel
from app.plan.plan_impact import PlanImpact
from app.plan.plan_outcome import PlanOutcome
from app.plan.plan_estimate import PlanEstimate
from app.plan.plan_scenario import PlanScenario
from app.plan.plan_simulation import PlanSimulation
from app.plan.plan_config import HIGH_QUANTILE, LOW_QUANTILE, SEED, SIMULATIONS


class PlanSimulator:
    """Runs a what-if scenario as a Monte Carlo simulation over the risk cells. Every
    run draws the accidents of each cell from a Poisson distribution with the rate of
    the planning model, adjusted for the cold snap and the replaced pipe, and sums
    their resident-hours, which gives the spread of K1 as well as its mean."""

    def __init__(self, model: PlanModel) -> None:
        self._model = model

    def simulate(self, data: PlanData, impact: PlanImpact,
            scenario: PlanScenario) -> PlanSimulation:
        days = scenario.horizon_days
        base = self._model.rates(data.cells, impact, days)
        rates = self._model.rates(data.cells, impact, days, scenario.temperature)
        replaced = list(scenario.replaced)
        rates = rates * self._model.remaining(data.cells, data.pieces, replaced, impact)
        cost = self._model.cost(data.cells, impact)
        length = data.pieces.loc[data.pieces["id"].isin(replaced), "length_m"].sum()

        return PlanSimulation(
            scenario=scenario,
            base=self._outcome(base, cost),
            result=self._outcome(rates, cost),
            replaced_km=round(float(length) / 1000, 2),
            cold_multiplier=round(self._model.cold(scenario.temperature), 2),
            impact=impact
        )

    def _outcome(self, rates: np.ndarray, cost: np.ndarray) -> PlanOutcome:
        # A fixed seed, so the same scenario always
        # gives the same numbers.
        generator = np.random.default_rng(SEED)
        counts = generator.poisson(rates, size=(SIMULATIONS, len(rates)))
        return PlanOutcome(
            accidents=self._estimate(counts.sum(axis=1)),
            k1=self._estimate(counts @ cost)
        )

    def _estimate(self, values: np.ndarray) -> PlanEstimate:
        low, high = np.quantile(values, [LOW_QUANTILE, HIGH_QUANTILE])
        return PlanEstimate(
            mean=round(float(values.mean()), 1), low=round(float(low), 1),
            high=round(float(high), 1)
        )
