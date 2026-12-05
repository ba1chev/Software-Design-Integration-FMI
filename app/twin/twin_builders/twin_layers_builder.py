from sqlalchemy.orm import Session

from app.twin import TwinLayers


def build_twin_layers(session: Session) -> TwinLayers:
    return TwinLayers(session)
