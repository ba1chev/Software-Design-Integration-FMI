import numpy as np
import pandas as pd

from app.model.model_risk.model_risk_data import ModelRiskData
from app.model.model_risk.model_risk_config import HALF_LIFE_DAYS, HISTORY_START
from app.model.model_risk.model_risk_config import NEVER_DAYS, PERIOD_MONTHS


class ModelRiskFeatures:
    """Builds the features of every cell as they were known at a given moment, and the
    training panel of consecutive periods with the label of each. History features
    weigh past outages by an exponential decay, so the same code serves training,
    evaluation and today's scoring without looking into the future."""

    def snapshot(self, data: ModelRiskData, at: pd.Timestamp) -> pd.DataFrame:
        cells = data.cells.copy()
        past = data.outages[data.outages["started_at"] < at]
        age_days = (at - past["started_at"]).dt.total_seconds() / 86400
        past = past.assign(weight=np.power(0.5, age_days / HALF_LIFE_DAYS))
        accidents = past[past["kind"] == "accident"]

        cells["accidents_decayed"] = self._sum(cells, accidents)
        cells["neighbour_accidents_decayed"] = self._neighbours(cells, accidents)
        cells["repairs_decayed"] = self._sum(cells, past[past["kind"] == "repairs"])
        last = accidents.groupby(["i", "j"])["started_at"].max()
        days = (at - last).dt.days.reindex(self._index(cells))
        cells["days_since_accident"] = days.fillna(NEVER_DAYS).to_numpy()
        return cells

    def label(self, data: ModelRiskData, cells: pd.DataFrame, start: pd.Timestamp,
            end: pd.Timestamp) -> np.ndarray:
        outages = data.outages
        window = outages[
            (outages["kind"] == "accident")
            & (outages["started_at"] >= start) & (outages["started_at"] < end)
        ]
        hit = set(zip(window["i"], window["j"], strict=True))
        return np.array([key in hit for key in self._index(cells)])

    def panel(self, data: ModelRiskData, end: pd.Timestamp) -> pd.DataFrame:
        # Periods are laid back from the end, so the
        # last one closes exactly at the given moment.
        period = pd.DateOffset(months=PERIOD_MONTHS)
        starts = []
        start = end - period
        while start >= pd.Timestamp(HISTORY_START, tz="UTC"):
            starts.append(start)
            start = start - period

        frames = []
        for start in reversed(starts):
            cells = self.snapshot(data, start)
            cells["label"] = self.label(data, cells, start, start + period)
            cells["period"] = start
            frames.append(cells)
        return pd.concat(frames, ignore_index=True)

    def _sum(self, cells: pd.DataFrame, outages: pd.DataFrame) -> np.ndarray:
        sums = outages.groupby(["i", "j"])["weight"].sum()
        return sums.reindex(self._index(cells)).fillna(0).to_numpy()

    def _neighbours(self, cells: pd.DataFrame, outages: pd.DataFrame) -> np.ndarray:
        # Every outage is copied to the eight cells
        # around its own, then summed like the cell.
        shifted = [
            outages.assign(i=outages["i"] + di, j=outages["j"] + dj)
            for di in (-1, 0, 1) for dj in (-1, 0, 1) if (di, dj) != (0, 0)
        ]
        return self._sum(cells, pd.concat(shifted))

    def _index(self, cells: pd.DataFrame) -> pd.MultiIndex:
        return pd.MultiIndex.from_frame(cells[["i", "j"]])
