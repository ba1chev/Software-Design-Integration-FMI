from pathlib import Path
from dataclasses import dataclass

from app.collect.collect_meteo.collect_meteo_config import FORECAST_DAYS, LATITUDE
from app.collect.collect_meteo.collect_meteo_config import LONGITUDE, PAST_DAYS


@dataclass(frozen=True)
class CollectMeteoInput:
    """Immutable options for one download of the hourly weather from Open-Meteo: the
    folder of the raw files, the point, the days of the past and of the forecast and
    the HTTP timeout. The defaults are the centre of Sofia, the longest past the
    endpoint allows and the seven days of the forecast horizon."""

    raw_dir: Path
    latitude: float = LATITUDE
    longitude: float = LONGITUDE
    past_days: int = PAST_DAYS
    forecast_days: int = FORECAST_DAYS
    timeout: float = 30.0
