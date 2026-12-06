from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ForecastData:
    """Inputs of the accident forecast loaded from PostGIS in one go: the start time
    of every accident and the daily mean temperature of every day with weather data,
    observed or forecast. The forecast and its backtest both read these two series,
    so a backtest day sees the same kind of inputs as today."""

    # Start times of the accidents (UTC).
    accidents: pd.Series
    # Daily mean temperature by Sofia day.
    temperatures: pd.Series
