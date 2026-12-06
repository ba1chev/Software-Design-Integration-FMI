from datetime import UTC, datetime

import pandas as pd

from app.plan.plan_model import PlanModel
from app.plan.plan_dataset import PlanDataset
from app.plan.plan_window import PlanWindow
from app.plan.plan_scenario import PlanScenario
from app.plan.plan_scheduler import PlanScheduler
from app.plan.plan_config import WINDOW_DAYS
from app.plan.plan_simulator import PlanSimulator
from app.plan.plan_simulation import PlanSimulation
from app.plan.plan_recommender import PlanRecommender
from app.plan.plan_recommendation import PlanRecommendation


class Plan:
    """Entry point of the decision support of the twin: recommendations within a
    budget, what-if scenarios and windows for planned repairs. Recommendations and
    scenarios load the current cells, pieces and accidents and measure the impact of
    an accident as of now, so the two always rest on the same numbers."""

    def __init__(self, dataset: PlanDataset, model: PlanModel,
            recommender: PlanRecommender, simulator: PlanSimulator,
            scheduler: PlanScheduler) -> None:
        self._dataset = dataset
        self._model = model
        self._recommender = recommender
        self._simulator = simulator
        self._scheduler = scheduler

    def recommend(self, budget_km: float) -> PlanRecommendation:
        data = self._dataset.load()
        impact = self._model.impact(data.accidents, self._now())
        return self._recommender.recommend(data, impact, budget_km)

    def simulate(self, scenario: PlanScenario) -> PlanSimulation:
        data = self._dataset.load()
        impact = self._model.impact(data.accidents, self._now())
        return self._simulator.simulate(data, impact, scenario)

    def windows(self, hours: int, district: str | None = None) -> list[PlanWindow]:
        forecast = self._dataset.forecast_hours(WINDOW_DAYS)
        outages = self._dataset.district_outages(district)
        return self._scheduler.windows(forecast, outages, hours)

    def _now(self) -> pd.Timestamp:
        return pd.Timestamp(datetime.now(UTC))
