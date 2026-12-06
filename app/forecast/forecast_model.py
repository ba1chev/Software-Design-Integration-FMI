import numpy as np
import pandas as pd

from app.plan.plan_model import PlanModel
from app.plan.plan_config import CALIBRATION_DAYS, TIMEZONE
from app.forecast.forecast_data import ForecastData
from app.forecast.forecast_config import HORIZON_DAYS


class ForecastModel:
    """Expected accidents on each of the next days: the level of the last 90 days,
    raised on cold days by the cold effect of the planning model. The naive forecast
    repeats the count of the last seven days, which is what K4 compares with,
    because that is what a dispatcher would guess without the twin."""

    def __init__(self, model: PlanModel) -> None:
        self._model = model

    def days(self, at: pd.Timestamp) -> list[pd.Timestamp]:
        start = at.tz_convert(TIMEZONE).normalize()
        return [start + pd.Timedelta(days=offset) for offset in range(HORIZON_DAYS)]

    def level(self, accidents: pd.Series, at: pd.Timestamp) -> float:
        window = (accidents < at) & (accidents >= at - pd.Timedelta(days=CALIBRATION_DAYS))
        return float(window.sum() / CALIBRATION_DAYS)

    def expected(self, data: ForecastData, at: pd.Timestamp) -> np.ndarray:
        level = self.level(data.accidents, at)
        temperatures = [self.temperature(data, day) for day in self.days(at)]
        return np.array([level * self._model.cold(t) for t in temperatures])

    def temperature(self, data: ForecastData, day: pd.Timestamp) -> float | None:
        value = data.temperatures.get(day.date())
        return None if value is None or pd.isna(value) else round(float(value), 1)

    def naive(self, accidents: pd.Series, at: pd.Timestamp) -> int:
        return int(((accidents < at) & (accidents >= at - pd.Timedelta(days=7))).sum())

    def actual(self, accidents: pd.Series, at: pd.Timestamp) -> int:
        end = at + pd.Timedelta(days=HORIZON_DAYS)
        return int(((accidents >= at) & (accidents < end)).sum())
