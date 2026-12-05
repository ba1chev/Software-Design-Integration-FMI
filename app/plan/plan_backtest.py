from dataclasses import asdict

import pandas as pd
from sqlalchemy.orm import Session

from db.db_models import ModelRun
from app.plan.plan_model import PlanModel
from app.plan.plan_impact import PlanImpact
from app.plan.plan_dataset import PlanDataset
from app.plan.plan_recommender import PlanRecommender
from app.plan.plan_backtest_input import PlanBacktestInput
from app.model.model_risk.model_risk_config import FEATURES
from app.plan.plan_backtest_output import PlanBacktestOutput
from app.model.model_risk import ModelRiskDataset, ModelRiskFeatures, ModelRiskTrainer
from app.plan.plan_config import (
    CALIBRATION_DAYS, COLD_EFFECT, MIN_PIECE_M, PLAN_HORIZON_DAYS, TRUNK_DISTANCE_M
)


class PlanBacktest:
    """Measures K1 on accidents that really happened: a plan is made at the cutoff
    from the risk model trained before it, and the resident-hours of the accidents
    after the cutoff are split by how much pipe the plan replaced in their cells.
    The recommendation and the age baseline get the same budget, as the target of
    K1 requires, and the run is recorded with its figures."""

    def __init__(self, session: Session, dataset: PlanDataset,
            risk_dataset: ModelRiskDataset, features: ModelRiskFeatures,
            trainer: ModelRiskTrainer, model: PlanModel,
            recommender: PlanRecommender) -> None:
        self._session = session
        self._dataset = dataset
        self._risk_dataset = risk_dataset
        self._features = features
        self._trainer = trainer
        self._model = model
        self._recommender = recommender

    def run(self, input: PlanBacktestInput) -> PlanBacktestOutput:
        pieces = self._dataset.build_pieces()
        data = self._dataset.load()
        now = pd.Timestamp(input.now)
        cutoff = pd.Timestamp(input.cutoff, tz="UTC")

        cells = self._at_cutoff(data.cells, cutoff)
        impact = self._model.impact(data.accidents, cutoff)
        values = self._model.values(cells, data.pieces, impact, PLAN_HORIZON_DAYS)
        test = self._test(data.accidents, cells, impact, cutoff, now)
        test_k1 = float(test["cost"].sum())
        history = pd.Series(cells["history"].to_numpy(), index=cells["id"])

        budgets = {}
        for budget_km in input.budgets_km:
            budget_m = budget_km * 1000
            plans = {
                "recommended": self._recommender.choose(data.pieces, values, budget_m),
                "age": self._recommender.by_age(cells, data.pieces, budget_m),
                "history": self._recommender.by_rank(data.pieces, history, budget_m)
            }
            avoided = {
                name: self._avoided(cells, data.pieces, test, replaced)
                for name, replaced in plans.items()
            }
            budgets[f"{budget_km:g}"] = {
                **{name: self._share(a, test_k1) for name, a in avoided.items()},
                # How much more the recommendation
                # avoids than the age rule (K1).
                "gain": self._gain(avoided["recommended"], avoided["age"]),
                "gain_history": self._gain(avoided["recommended"], avoided["history"])
            }

        run = ModelRun(
            model="plan",
            trained_at=input.now,
            metrics={
                "cutoff": input.cutoff,
                "test_accidents": len(test),
                "test_k1": round(test_k1),
                "budgets": budgets,
                "impact": asdict(impact)
            },
            params={
                "horizon_days": PLAN_HORIZON_DAYS, "min_piece_m": MIN_PIECE_M,
                "trunk_distance_m": TRUNK_DISTANCE_M,
                "calibration_days": CALIBRATION_DAYS, "cold_effect": COLD_EFFECT
            }
        )
        self._session.add(run)
        self._session.commit()

        return PlanBacktestOutput(
            run_id=run.id, pieces=pieces, test_accidents=len(test),
            test_k1=round(test_k1), budgets=budgets
        )

    def _at_cutoff(self, cells: pd.DataFrame, cutoff: pd.Timestamp) -> pd.DataFrame:
        # The risk model as it was at the cutoff,
        # trained only on the periods before it,
        # and the history the baseline ranks by.
        data = self._risk_dataset.load()
        booster = self._trainer.train(self._features.panel(data, cutoff))
        snapshot = self._features.snapshot(data, cutoff).set_index("id")
        snapshot["probability"] = booster.predict(snapshot[list(FEATURES)])
        neighbours = snapshot["neighbour_accidents_decayed"]
        snapshot["history"] = snapshot["accidents_decayed"] + 0.5 * neighbours
        known = snapshot[["probability", "history"]].reindex(cells["id"]).fillna(0)
        return cells.assign(
            probability=known["probability"].to_numpy(),
            history=known["history"].to_numpy()
        )

    def _test(self, accidents: pd.DataFrame, cells: pd.DataFrame, impact: PlanImpact,
            cutoff: pd.Timestamp, now: pd.Timestamp) -> pd.DataFrame:
        # Resident-hours of every held-out accident;
        # the published duration stands in for the
        # real one until the live data has it.
        window = accidents[
            (accidents["started_at"] >= cutoff) & (accidents["started_at"] < now)
        ]
        ids = {(i, j): cell for cell, i, j in zip(cells["id"], cells["i"], cells["j"])}
        hours = window["hours"].fillna(impact.hours_per_accident)
        return pd.DataFrame({
            "cell_id": [ids.get((i, j)) for i, j in zip(window["i"], window["j"])],
            "near_trunk": window["near_trunk"].to_numpy(),
            "cost": (window["heated_residents"] * hours).to_numpy()
        })

    def _avoided(self, cells: pd.DataFrame, pieces: pd.DataFrame, test: pd.DataFrame,
            replaced: list[str]) -> float:
        # Only an accident near a trunk pipe can be
        # avoided, in the share of the pipe of its
        # cell that the plan replaced.
        share = self._model.replaced_share(cells, pieces, replaced)
        share = pd.Series(share, index=cells["id"]).reindex(test["cell_id"]).fillna(0)
        near = test["near_trunk"].to_numpy()
        return float((test["cost"].to_numpy() * share.to_numpy() * near).sum())

    def _gain(self, avoided: float, baseline: float) -> float | None:
        return round(avoided / baseline - 1, 3) if baseline > 0 else None

    def _share(self, avoided: float, total: float) -> float | None:
        return round(avoided / total, 4) if total > 0 else None
