from pathlib import Path

import lightgbm as lgb
import pandas as pd
from sqlalchemy.orm import Session

from db.db_models import ModelRun
from app.model.model_risk.model_risk_data import ModelRiskData
from app.model.model_risk.model_risk_input import ModelRiskInput
from app.model.model_risk.model_risk_output import ModelRiskOutput
from app.model.model_risk.model_risk_scorer import ModelRiskScorer
from app.model.model_risk.model_risk_dataset import ModelRiskDataset
from app.model.model_risk.model_risk_trainer import ModelRiskTrainer
from app.model.model_risk.model_risk_features import ModelRiskFeatures
from app.model.model_risk.model_risk_evaluator import ModelRiskEvaluator
from app.model.model_risk.model_risk_config import (
    HALF_LIFE_DAYS, PARAMS, PERIOD_MONTHS, ROUNDS, TOP_SHARE
)


class ModelRisk:
    """Runs the risk model end to end: grid, data, evaluation and today's scores. The
    evaluation trains a model on the periods before the cutoff and checks K3 on the
    accidents after it, then a second model trained on all periods scores the cells
    as of now and the run is recorded together with its metrics."""

    def __init__(self, session: Session, dataset: ModelRiskDataset,
            features: ModelRiskFeatures, trainer: ModelRiskTrainer,
            evaluator: ModelRiskEvaluator, scorer: ModelRiskScorer) -> None:
        self._session = session
        self._dataset = dataset
        self._features = features
        self._trainer = trainer
        self._evaluator = evaluator
        self._scorer = scorer

    def run(self, input: ModelRiskInput) -> ModelRiskOutput:
        self._dataset.build_grid()
        data = self._dataset.load()
        now = pd.Timestamp(input.now)
        cutoff = pd.Timestamp(input.cutoff, tz="UTC")

        k3, test_accidents = self._evaluate(data, cutoff, now)

        panel = self._features.panel(data, now)
        booster = self._trainer.train(panel)
        cells = self._features.snapshot(data, now)
        self._scorer.save(booster, cells, input.now)
        self._save_model(booster, input.model_dir)
        importance = self._importance(booster)

        run = ModelRun(
            model="risk",
            trained_at=input.now,
            metrics={
                "k3": k3,
                "cutoff": input.cutoff,
                "test_accidents": test_accidents,
                "cells": len(cells),
                "train_rows": len(panel),
                "positives": int(panel["label"].sum()),
                "importance": importance
            },
            params={
                **PARAMS, "rounds": ROUNDS, "period_months": PERIOD_MONTHS,
                "half_life_days": HALF_LIFE_DAYS, "top_share": TOP_SHARE
            }
        )
        self._session.add(run)
        self._session.commit()

        return ModelRiskOutput(
            run_id=run.id, cells=len(cells), train_rows=len(panel),
            positives=int(panel["label"].sum()), test_accidents=test_accidents, k3=k3,
            importance=importance
        )

    def _evaluate(self, data: ModelRiskData, cutoff: pd.Timestamp,
            now: pd.Timestamp) -> tuple[dict[str, float], int]:
        # Trained only on periods that end before the
        # cutoff, so the test accidents are unseen.
        booster = self._trainer.train(self._features.panel(data, cutoff))
        cells = self._features.snapshot(data, cutoff)
        scores = self._scorer.predict(booster, cells)

        outages = data.outages
        test = outages[
            (outages["kind"] == "accident")
            & (outages["started_at"] >= cutoff) & (outages["started_at"] < now)
        ]
        ids = {(i, j): cell for cell, i, j in zip(cells["id"], cells["i"], cells["j"])}
        accident_cells = [ids.get((i, j)) for i, j in zip(test["i"], test["j"])]
        return self._evaluator.evaluate(cells, scores, accident_cells), len(test)

    def _importance(self, booster: lgb.Booster) -> dict[str, float]:
        gains = booster.feature_importance(importance_type="gain")
        total = gains.sum() or 1
        pairs = zip(booster.feature_name(), gains, strict=True)
        return {name: round(float(gain / total), 3) for name, gain in pairs}

    def _save_model(self, booster: lgb.Booster, model_dir: Path) -> None:
        model_dir.mkdir(parents=True, exist_ok=True)
        booster.save_model(str(model_dir / "risk.txt"))
