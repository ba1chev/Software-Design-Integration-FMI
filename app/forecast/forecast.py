from datetime import datetime

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from db.db_models import ModelRun
from app.plan.plan_estimate import PlanEstimate
from app.forecast.forecast_day import ForecastDay
from app.forecast.forecast_model import ForecastModel
from app.forecast.forecast_output import ForecastOutput
from app.forecast.forecast_dataset import ForecastDataset
from app.forecast.forecast_backtest import ForecastBacktest
from app.forecast.forecast_evaluation import ForecastEvaluation
from app.forecast.forecast_config import BACKTEST_START, HORIZON_DAYS
from app.plan.plan_config import HIGH_QUANTILE, LOW_QUANTILE, SEED, SIMULATIONS


class Forecast:
    """Entry point of the accident forecast (K4): the forecast of the next week for
    the map and the backtest that the model job records. The band of the total comes
    from Poisson draws of every day, the same way the scenarios get theirs."""

    def __init__(self, session: Session, dataset: ForecastDataset, model: ForecastModel,
            backtest: ForecastBacktest) -> None:
        self._session = session
        self._dataset = dataset
        self._model = model
        self._backtest = backtest

    def forecast(self, now: datetime) -> ForecastOutput:
        data = self._dataset.load()
        at = pd.Timestamp(now)
        expected = self._model.expected(data, at)
        days = [
            ForecastDay(
                day=day.date(), temperature_c=self._model.temperature(data, day),
                expected=round(float(value), 2)
            )
            for day, value in zip(self._model.days(at), expected, strict=True)
        ]
        return ForecastOutput(
            made_at=now, horizon_days=HORIZON_DAYS, days=days,
            total=self._total(expected), last_week=self._model.naive(data.accidents, at),
            accidents_per_day=round(self._model.level(data.accidents, at), 2)
        )

    def evaluate(self, now: datetime) -> ForecastEvaluation:
        data = self._dataset.load()
        start = pd.Timestamp(BACKTEST_START, tz="UTC")
        metrics = self._backtest.evaluate(data, start, pd.Timestamp(now))
        run = ModelRun(
            model="forecast", trained_at=now,
            metrics={**metrics, "cutoff": BACKTEST_START},
            params={"horizon_days": HORIZON_DAYS}
        )
        self._session.add(run)
        self._session.commit()
        return ForecastEvaluation(run_id=run.id, **metrics)

    def _total(self, expected: np.ndarray) -> PlanEstimate:
        generator = np.random.default_rng(SEED)
        totals = generator.poisson(expected, size=(SIMULATIONS, len(expected))).sum(axis=1)
        low, high = np.quantile(totals, [LOW_QUANTILE, HIGH_QUANTILE])
        return PlanEstimate(
            mean=round(float(expected.sum()), 1), low=float(low), high=float(high)
        )
