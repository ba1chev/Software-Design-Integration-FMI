import math

import numpy as np
import pandas as pd

from app.model.model_restoration.model_restoration_config import MIN_EVALUATED
from app.model.model_restoration.model_restoration_config import MIN_HOURS, PRIOR_OUTAGES


class ModelRestorationEstimator:
    """Predicts when the heating will be back (K2) by scaling the announced duration
    of an outage with the typical ratio of actual to announced duration of its kind.
    The ratio is a mean of log ratios shrunk towards one, so the announcement is the
    starting point and the data correct it as restored outages accumulate."""

    def fit(self, outages: pd.DataFrame) -> dict[str, float]:
        # Only kinds with restored outages get a ratio;
        # the others keep the announced time and the
        # map shows no prediction for them.
        ratios: dict[str, float] = {}
        if outages.empty:
            return ratios

        logs = np.log(
            outages["actual_hours"].clip(lower=MIN_HOURS) / outages["announced_hours"]
        )
        for kind, values in logs.groupby(outages["kind"]):
            shrunk = values.sum() / (len(values) + PRIOR_OUTAGES)
            ratios[str(kind)] = round(math.exp(shrunk), 3)
        return ratios

    def predict(self, outages: pd.DataFrame, ratios: dict[str, float]) -> np.ndarray:
        scale = outages["kind"].map(ratios).fillna(1.0).to_numpy()
        return outages["announced_hours"].to_numpy() * scale

    def evaluate(self, outages: pd.DataFrame) -> dict[str, float | int | None]:
        # Every outage is predicted from those restored
        # before it started, as the twin would have.
        predicted = [
            self.predict(
                outages.iloc[[i]],
                self.fit(outages[outages["restored_at"] < row.started_at])
            )[0]
            for i, row in enumerate(outages.itertuples(index=False))
        ]
        actual = outages["actual_hours"].to_numpy()
        evaluated = len(actual)
        if not evaluated:
            return {
                "evaluated": 0, "mae_model": None, "mae_announced": None, "k2": None
            }

        mae_model = float(np.abs(np.array(predicted) - actual).mean())
        mae_announced = float(np.abs(outages["announced_hours"].to_numpy() - actual).mean())
        k2 = None
        if evaluated >= MIN_EVALUATED and mae_announced > 0:
            k2 = round(1 - mae_model / mae_announced, 3)
        return {
            "evaluated": evaluated, "mae_model": round(mae_model, 2),
            "mae_announced": round(mae_announced, 2), "k2": k2
        }
