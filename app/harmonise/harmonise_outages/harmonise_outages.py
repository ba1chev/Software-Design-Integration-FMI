from typing import Any
from datetime import datetime

from db.db_models import Outage
from app.harmonise import HarmoniseGeoJSONReader, HarmoniseWriter
from app.harmonise import HarmoniseBase, HarmoniseGeometry, HarmoniseOutput
from app.collect.collect_toplo.collect_toplo_config import ID_FIELD, TYPE_NAMES
from app.harmonise.harmonise_outages.harmonise_outages_config import UNKNOWN_KIND
from app.harmonise.harmonise_outages.harmonise_outages_input import (
    HarmoniseOutagesInput
)
from app.harmonise.harmonise_outages.harmonise_outages_timeline import (
    HarmoniseOutagesTimeline
)
from app.harmonise.harmonise_outages.harmonise_outages_sighting import (
    HarmoniseOutagesSighting
)


class HarmoniseOutages(HarmoniseBase[
    HarmoniseOutagesInput, HarmoniseOutput
]):
    """Loads every record ever published on the toplo.bg map into the outages table,
    with the first and last poll that saw it. The type code becomes a readable kind,
    the dates are parsed as UTC and the polygons of a record are merged into one
    multipolygon, so a record without a drawable zone keeps an empty geometry."""

    def __init__(self, reader: HarmoniseGeoJSONReader, geometry: HarmoniseGeometry,
            timeline: HarmoniseOutagesTimeline, writer: HarmoniseWriter) -> None:
        self._reader = reader
        self._geometry = geometry
        self._timeline = timeline
        self._writer = writer

    def harmonise(self, input: HarmoniseOutagesInput) -> HarmoniseOutput:
        sightings, skipped = self._timeline.build(input.raw_dirs)
        rows = [self._row(sighting) for sighting in sightings]
        rows_written = self._writer.upsert(Outage, rows)
        return HarmoniseOutput(rows=rows_written, skipped=skipped)

    def _row(self, sighting: HarmoniseOutagesSighting) -> dict[str, Any]:
        record = sighting.record
        # A record can list several zones; merging
        # them keeps one geometry per outage.
        parts = self._reader.geometries(record.get("GeolocationSerialized"))
        geom = self._geometry.multipolygon(self._geometry.union(parts))
        return {
            "id": str(record[ID_FIELD]),
            "kind": TYPE_NAMES.get(self._int(record.get("Type")), UNKNOWN_KIND),
            "status": self._int(record.get("Status")),
            "name": record.get("Name"),
            "region": record.get("Region"),
            "addresses": record.get("Addresses"),
            "locally": str(record.get("Locally")).lower() == "true",
            "starts_at": self._date(record.get("FromDate")),
            "expected_until": self._date(record.get("UntilDate")),
            "published_at": self._date(record.get("CreatedOn")),
            "first_seen_at": sighting.first_seen_at,
            "last_seen_at": sighting.last_seen_at,
            "gone_at": sighting.gone_at,
            "geom": geom
        }

    def _int(self, value: Any) -> int | None:
        # Older captures store the codes as strings.
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    def _date(self, value: str | None) -> datetime | None:
        if not value:
            return None

        return datetime.fromisoformat(value)
