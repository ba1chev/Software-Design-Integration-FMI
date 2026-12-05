import json
from datetime import UTC, datetime

import httpx

from app.collect import CollectBase
from app.collect.collect_meteo.collect_meteo_input import CollectMeteoInput
from app.collect.collect_meteo.collect_meteo_config import FORECAST_URL
from app.collect.collect_meteo.collect_meteo_output import CollectMeteoOutput
from app.collect.collect_meteo.collect_meteo_config import HOURLY_VARIABLES


class CollectMeteo(CollectBase[
    CollectMeteoInput, CollectMeteoOutput
]):
    """Collector of the hourly temperature, precipitation and wind in Sofia from the
    Open-Meteo forecast endpoint, past and forecast in one response. Each download is
    saved in UTC under its fetch time together with that time, so the harmonisation
    can tell which hours were still a forecast when they were fetched."""

    def __init__(self, client: httpx.Client) -> None:
        self._client = client

    def collect(self, input: CollectMeteoInput) -> CollectMeteoOutput:
        fetched_at = datetime.now(UTC)
        params = {
            "latitude": input.latitude,
            "longitude": input.longitude,
            "hourly": ",".join(HOURLY_VARIABLES),
            "past_days": input.past_days,
            "forecast_days": input.forecast_days,
            "timezone": "UTC"
        }

        try:
            response = self._client.get(
                FORECAST_URL, params=params, timeout=input.timeout
            )
            response.raise_for_status()
            data = response.json()
            hours = len(data["hourly"]["time"])
        except Exception as e:
            return CollectMeteoOutput(
                fetched_at=fetched_at, path=None, hours=0, error=str(e)
            )

        input.raw_dir.mkdir(parents=True, exist_ok=True)
        path = input.raw_dir / fetched_at.strftime("%Y-%m-%dT%H%M%SZ.json")
        payload = {"fetched_at": fetched_at.isoformat(), **data}
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return CollectMeteoOutput(fetched_at=fetched_at, path=path, hours=hours)
