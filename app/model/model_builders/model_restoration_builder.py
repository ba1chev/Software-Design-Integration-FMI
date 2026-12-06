from sqlalchemy.orm import Session

from app.model.model_restoration import ModelRestoration, ModelRestorationEstimator


def build_restoration_model(session: Session) -> ModelRestoration:
    return ModelRestoration(session, ModelRestorationEstimator())
