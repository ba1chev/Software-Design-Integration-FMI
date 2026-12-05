import math
from datetime import datetime

import lightgbm as lgb
import pandas as pd
from sqlalchemy import delete
from sqlalchemy.orm import Session

from db.db_models import RiskScore
from app.model.model_risk.model_risk_config import FEATURES, STATIC_FEATURES
from app.model.model_risk.model_risk_config import TOP_FACTORS, TOP_SHARE


class ModelRiskScorer:
    """Scores the cells with a trained risk model and stores the result. Besides the
    score and its percentile, every cell keeps its strongest factors from the exact
    tree SHAP values of LightGBM, so each cell on the map comes with the features
    that raised or lowered its risk the most."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def predict(self, booster: lgb.Booster, cells: pd.DataFrame) -> pd.Series:
        scores = booster.predict(cells[list(FEATURES)])
        return pd.Series(scores, index=cells["id"])

    def save(self, booster: lgb.Booster, cells: pd.DataFrame,
            scored_at: datetime) -> int:
        scores = self.predict(booster, cells)
        percentiles = scores.rank(pct=True) * 100
        top = set(scores.nlargest(math.ceil(len(scores) * TOP_SHARE)).index)
        # One column per feature plus the bias, in
        # log-odds, the same units as the trees.
        contributions = booster.predict(cells[list(FEATURES)], pred_contrib=True)

        rows = []
        for index, cell in enumerate(cells.itertuples(index=False)):
            values = {
                f: self._value(getattr(cell, f)) for f in FEATURES + STATIC_FEATURES
            }
            ranked = sorted(
                zip(FEATURES, map(float, contributions[index][:-1]), strict=True),
                key=lambda item: abs(item[1]), reverse=True
            )
            rows.append(RiskScore(
                cell_id=cell.id,
                scored_at=scored_at,
                score=float(scores[cell.id]),
                percentile=round(float(percentiles[cell.id]), 1),
                top=cell.id in top,
                factors=[
                    {"feature": f, "value": values[f], "contribution": round(c, 4)}
                    for f, c in ranked[:TOP_FACTORS]
                ],
                features=values
            ))

        # Only the latest scoring is kept; the run
        # history lives in model_runs.
        self._session.execute(delete(RiskScore))
        self._session.add_all(rows)
        self._session.commit()
        return len(rows)

    def _value(self, value: float) -> float | None:
        return None if pd.isna(value) else round(float(value), 3)
