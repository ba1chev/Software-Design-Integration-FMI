from sqlalchemy.orm import Session

from app.model.model_risk import (
    ModelRisk, ModelRiskDataset, ModelRiskEvaluator, ModelRiskFeatures,
    ModelRiskScorer, ModelRiskTrainer
)


def build_risk_model(session: Session) -> ModelRisk:
    return ModelRisk(
        session, ModelRiskDataset(session), ModelRiskFeatures(), ModelRiskTrainer(),
        ModelRiskEvaluator(), ModelRiskScorer(session)
    )
