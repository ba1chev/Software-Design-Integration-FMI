from sqlalchemy.orm import Session

from app.twin import TwinModels


def build_twin_models(session: Session) -> TwinModels:
    return TwinModels(session)
