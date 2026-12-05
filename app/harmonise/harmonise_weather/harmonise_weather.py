import json
from datetime import UTC, datetime

from db.db_models import WeatherHour
from app.harmonise import HarmoniseWriter
from app.harmonise import HarmoniseBase, HarmoniseFileInput, HarmoniseOutput
from app.harmonise.harmonise_weather.harmonise_weather_config import HOURLY_COLUMNS


class HarmoniseWeather(HarmoniseBase[
    HarmoniseFileInput, HarmoniseOutput
]):
    """Loads one saved Open-Meteo response into the weather_hours table, one row per
    hour of the past and of the forecast. An hour after the fetch time is marked as a
    forecast, and because rows are upserted by hour, a later download replaces the
    forecast with the observed values."""

    def __init__(self, writer: HarmoniseWriter) -> None:
        self._writer = writer

    def harmonise(self, input: HarmoniseFileInput) -> HarmoniseOutput:
        data = json.loads(input.path.read_text(encoding="utf-8"))
        fetched_at = datetime.fromisoformat(data["fetched_at"])
        hourly = data["hourly"]

        rows = []
        for index, time in enumerate(hourly["time"]):
            # Times are naive, but requested in UTC.
            hour = datetime.fromisoformat(time).replace(tzinfo=UTC)
            row = {"hour": hour, "is_forecast": hour > fetched_at}
            for source, column in HOURLY_COLUMNS.items():
                row[column] = hourly[source][index]
            rows.append(row)

        rows_written = self._writer.upsert(WeatherHour, rows)
        return HarmoniseOutput(rows=rows_written, skipped=0)
