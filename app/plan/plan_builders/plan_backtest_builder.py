from sqlalchemy.orm import Session

from app.plan import PlanBacktest, PlanDataset, PlanModel, PlanRecommender
from app.model.model_risk import ModelRiskDataset, ModelRiskFeatures, ModelRiskTrainer


def build_plan_backtest(session: Session) -> PlanBacktest:
    model = PlanModel()
    return PlanBacktest(
        session, PlanDataset(session), ModelRiskDataset(session), ModelRiskFeatures(),
        ModelRiskTrainer(), model, PlanRecommender(model)
    )
