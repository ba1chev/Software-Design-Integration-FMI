from typing import Annotated

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends

from app.twin import TwinModelRun
from db.db_builders import build_database
from app.twin.twin_builders import build_twin_models

router = APIRouter()
# Shared database, whose get_session gives
# every request its own session.
database = build_database()


@router.get("/models")
def models(db: Annotated[Session, Depends(database.get_session)]) -> list[TwinModelRun]:
    """Latest training run of every model with its evaluation against the baselines."""
    return build_twin_models(db).latest()
