from typing import Annotated
from datetime import UTC, datetime

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends

from app.forecast import ForecastOutput
from db.db_builders import build_database
from app.forecast.forecast_builders import build_forecast

router = APIRouter()
# Shared database, whose get_session gives
# every request its own session.
database = build_database()


@router.get("/forecast")
def forecast(db: Annotated[Session, Depends(database.get_session)]) -> ForecastOutput:
    """Expected accidents on each of the next seven days (K4) from the recent level
    and the temperature forecast, with the band of the total and the count of the
    last seven days for comparison."""
    return build_forecast(db).forecast(datetime.now(UTC))
