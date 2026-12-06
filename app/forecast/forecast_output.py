from datetime import datetime
from dataclasses import dataclass

from app.plan.plan_estimate import PlanEstimate
from app.forecast.forecast_day import ForecastDay


@dataclass(frozen=True)
class ForecastOutput:
    """Accident forecast for the next days (K4): the expected accidents of every day,
    their total with the 10-90 % band and the naive forecast it is compared with,
    the count of the last seven days. The level comes from the recent accidents and
    the cold effect of the planning model."""

    made_at: datetime
    horizon_days: int
    days: list[ForecastDay]
    total: PlanEstimate
    # Accidents in the last seven days.
    last_week: int
    # Recent level in accidents per day.
    accidents_per_day: float
