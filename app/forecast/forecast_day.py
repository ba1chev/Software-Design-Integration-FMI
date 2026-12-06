from datetime import date
from dataclasses import dataclass


@dataclass(frozen=True)
class ForecastDay:
    """Expected accidents on one day of the forecast, with the daily mean temperature
    that raised it. A day without a temperature forecast keeps the plain level of
    the recent accidents, because the cold effect cannot be applied."""

    day: date
    temperature_c: float | None
    expected: float
