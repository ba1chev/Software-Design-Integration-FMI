import lightgbm as lgb
import pandas as pd

from app.model.model_risk.model_risk_config import FEATURES, MONOTONE, PARAMS, ROUNDS


class ModelRiskTrainer:
    """Trains the gradient boosted trees of the risk model on a panel of cells and
    periods. The label is whether an accident started in the cell during the period,
    and monotone constraints on the history features keep the model from learning
    implausible shapes on the small archive sample."""

    def train(self, panel: pd.DataFrame) -> lgb.Booster:
        constraints = [MONOTONE.get(feature, 0) for feature in FEATURES]
        params = {**PARAMS, "monotone_constraints": constraints}
        dataset = lgb.Dataset(panel[list(FEATURES)], label=panel["label"].astype(int))
        return lgb.train(params, dataset, num_boost_round=ROUNDS)
