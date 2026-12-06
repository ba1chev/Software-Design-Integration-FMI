import numpy as np
import pandas as pd

from app.forecast.forecast_data import ForecastData
from app.forecast.forecast_model import ForecastModel
from app.forecast.forecast_config import HORIZON_DAYS


class ForecastBacktest:
    """Measures K4 on the held-out window: from every day of the window it forecasts
    the next seven days with the data before that day and compares the total with
    the accidents that came. Observed temperatures stand in for the forecast, which
    in the cold months is a few tenths of a degree off for the next week."""

    def __init__(self, model: ForecastModel) -> None:
        self._model = model

    def evaluate(self, data: ForecastData, start: pd.Timestamp,
            end: pd.Timestamp) -> dict[str, float | int | None]:
        # The last origin must see a whole week.
        last = end - pd.Timedelta(days=HORIZON_DAYS)
        origins = pd.date_range(start, last, freq="D") if last >= start else []
        if not len(origins):
            return {"origins": 0, "mae_model": None, "mae_naive": None, "k4": None}

        model, naive, actual = [], [], []
        for at in origins:
            model.append(self._model.expected(data, at).sum())
            naive.append(self._model.naive(data.accidents, at))
            actual.append(self._model.actual(data.accidents, at))

        actual_array = np.array(actual)
        mae_model = float(np.abs(np.array(model) - actual_array).mean())
        mae_naive = float(np.abs(np.array(naive) - actual_array).mean())
        k4 = round(1 - mae_model / mae_naive, 3) if mae_naive > 0 else None
        return {
            "origins": len(origins), "mae_model": round(mae_model, 2),
            "mae_naive": round(mae_naive, 2), "k4": k4
        }
