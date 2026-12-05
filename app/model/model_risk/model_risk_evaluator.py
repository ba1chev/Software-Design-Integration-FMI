import math

import pandas as pd

from app.model.model_risk.model_risk_config import TOP_SHARE


class ModelRiskEvaluator:
    """Measures the K3 indicator: the share of accidents that started in the riskiest
    fifth of the cells. The same measure is computed for the model and for simple
    baselines, ranking by building age, by past accidents and by the number of heated
    dwellings, so the model has to prove it adds something."""

    def evaluate(self, cells: pd.DataFrame, scores: pd.Series,
            accident_cells: list[str | None]) -> dict[str, float]:
        ids = cells["id"]
        built_year = cells["built_year"].fillna(cells["built_year"].max())
        neighbours = cells["neighbour_accidents_decayed"]
        history = cells["accidents_decayed"] + 0.5 * neighbours
        rankings = {
            "model": scores,
            "age": pd.Series(-built_year.to_numpy(), index=ids),
            "history": pd.Series(history.to_numpy(), index=ids),
            "dwellings": pd.Series(cells["heated_dwellings"].to_numpy(), index=ids)
        }
        return {
            name: self.hit_rate(ranking, accident_cells)
            for name, ranking in rankings.items()
        }

    def hit_rate(self, scores: pd.Series, accident_cells: list[str | None]) -> float:
        if not accident_cells:
            return math.nan

        # An accident outside every cell can never be
        # in the top fifth, so it counts as a miss.
        top = set(scores.nlargest(math.ceil(len(scores) * TOP_SHARE)).index)
        hits = sum(cell in top for cell in accident_cells)
        return round(hits / len(accident_cells), 3)
