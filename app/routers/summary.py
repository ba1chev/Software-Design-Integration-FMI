from typing import Annotated

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends

from app.twin import TwinSummaryOutput
from db.db_builders import build_database
from app.twin.twin_builders import build_twin_summary

router = APIRouter()
# Shared database, whose get_session gives
# every request its own session.
database = build_database()


@router.get("/summary")
def summary(db: Annotated[Session, Depends(database.get_session)]) -> TwinSummaryOutput:
    """Headline figures: data freshness (K5), outages by state and kind, the people
    without heating now and the weather for the next 24 hours."""
    return build_twin_summary(db).summary()
