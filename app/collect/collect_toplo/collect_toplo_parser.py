import json
from typing import Any

from app.collect.collect_toplo.collect_toplo_config import ID_FIELD, RECORD_MARKER
from app.collect.collect_toplo.collect_toplo_config import VOLATILE_FIELDS


class CollectToploParser:
    """Extracts the published records from the HTML of the toplo.bg map. Each record is
    a JSON object in an inline script with the name, region, addresses, type code, dates
    and a GeoJSON polygon, and the records are returned sorted by their stable id and
    without the fields regenerated on every page load."""

    def __init__(self) -> None:
        self._decoder = json.JSONDecoder()

    def parse(self, html: str) -> list[dict[str, Any]]:
        records = []
        start = html.find(RECORD_MARKER)
        while start != -1:
            position = start + len(RECORD_MARKER)
            # A broken record must not hide the
            # others, so it is skipped silently.
            try:
                record, _ = self._decoder.raw_decode(html, position)
                if isinstance(record, dict) and ID_FIELD in record:
                    records.append(self._normalise(record))
            except json.JSONDecodeError:
                pass
            start = html.find(RECORD_MARKER, position)

        return sorted(records, key=lambda record: str(record[ID_FIELD]))

    def _normalise(self, record: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in record.items() if k not in VOLATILE_FIELDS}
