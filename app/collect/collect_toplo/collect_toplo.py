from datetime import UTC, datetime

import httpx

from app.collect import CollectBase
from app.collect.collect_toplo.collect_toplo_store import CollectToploStore
from app.collect.collect_toplo.collect_toplo_input import CollectToploInput
from app.collect.collect_toplo.collect_toplo_parser import CollectToploParser
from app.collect.collect_toplo.collect_toplo_output import CollectToploOutput


class CollectToplo(CollectBase[
    CollectToploInput, CollectToploOutput
]):
    """Collector of the breakdowns, repairs and affected zones published on the
    toplo.bg map, run every 15 minutes. It downloads the page, extracts the embedded
    records and stores a snapshot when they change, while a failed request or an empty
    page is logged as an error instead of being stored."""

    def __init__(self, client: httpx.Client, parser: CollectToploParser) -> None:
        self._client = client
        self._parser = parser

    def collect(self, input: CollectToploInput) -> CollectToploOutput:
        polled_at = datetime.now(UTC)
        store = CollectToploStore(input.raw_dir)

        try:
            response = self._client.get(input.url, timeout=input.timeout)
            response.raise_for_status()
            records = self._parser.parse(response.text)
        except Exception as e:
            store.log(polled_at, {"error": str(e)})
            return CollectToploOutput(
                polled_at=polled_at, records=0, changed=False, error=str(e)
            )

        # A page without records is more likely a
        # changed layout than a city with no outages.
        if not records:
            error = "no records found in the page"
            store.log(polled_at, {"error": error})
            return CollectToploOutput(
                polled_at=polled_at, records=0, changed=False, error=error
            )

        snapshot = store.save(polled_at, records)
        return CollectToploOutput(
            polled_at=polled_at, records=len(records), changed=snapshot is not None,
            snapshot=snapshot
        )
