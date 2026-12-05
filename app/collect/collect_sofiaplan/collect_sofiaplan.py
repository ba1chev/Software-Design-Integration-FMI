import json

import httpx

from app.collect import CollectBase
from app.collect.collect_sofiaplan.collect_sofiaplan_config import DATASET_URL
from app.collect.collect_sofiaplan.collect_sofiaplan_input import CollectSofiaplanInput
from app.collect.collect_sofiaplan.collect_sofiaplan_output import (
    CollectSofiaplanOutput
)


class CollectSofiaplan(CollectBase[
    CollectSofiaplanInput, CollectSofiaplanOutput
]):
    """Collector of the static GeoJSON datasets of the Sofiaplan open data API, such
    as the districts, the heating network and the census addresses. A dataset is saved
    as published under its id and reused on later runs, and a response that is not a
    feature collection is reported as an error instead of being stored."""

    def __init__(self, client: httpx.Client) -> None:
        self._client = client

    def collect(self, input: CollectSofiaplanInput) -> CollectSofiaplanOutput:
        path = input.raw_dir / f"{input.dataset_id}.geojson"
        if path.exists() and not input.refresh:
            features = len(json.loads(path.read_text(encoding="utf-8"))["features"])
            return CollectSofiaplanOutput(
                path=path, features=features, downloaded=False
            )

        url = DATASET_URL.format(dataset_id=input.dataset_id)
        try:
            response = self._client.get(url, timeout=input.timeout)
            response.raise_for_status()
            features = len(response.json()["features"])
        except Exception as e:
            return CollectSofiaplanOutput(
                path=None, features=0, downloaded=False, error=str(e)
            )

        input.raw_dir.mkdir(parents=True, exist_ok=True)
        path.write_bytes(response.content)
        return CollectSofiaplanOutput(path=path, features=features, downloaded=True)
