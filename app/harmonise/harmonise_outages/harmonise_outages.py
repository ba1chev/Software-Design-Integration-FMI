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
        sightings, skipped = self._timeline.build(input.raw_dir)
        rows = [self._row(sighting) for sighting in sightings]
        rows_written = self._writer.upsert(Outage, rows)
        return HarmoniseOutput(rows=rows_written, skipped=skipped)

    def _row(self, sighting: HarmoniseOutagesSighting) -> dict[str, Any]:
        record = sighting.record
        parts = self._reader.geometries(record.get("GeolocationSerialized"))
        geom = self._geometry.multipolygon(self._union(parts))
        return {
            "id": str(record[ID_FIELD]),
            "kind": TYPE_NAMES.get(record.get("Type"), UNKNOWN_KIND),
            "status": record.get("Status"),
            "name": record.get("Name"),
            "region": record.get("Region"),
            "addresses": record.get("Addresses"),
            "locally": record.get("Locally"),
            "starts_at": self._date(record.get("FromDate")),
            "expected_until": self._date(record.get("UntilDate")),
            "published_at": self._date(record.get("CreatedOn")),
            "first_seen_at": sighting.first_seen_at,
            "last_seen_at": sighting.last_seen_at,
            "geom": geom
        }

    def _union(self, parts: list) -> Any:
        if not parts:
            return None

        # A record can list several zones; merging
        # them keeps one geometry per outage.
        union = parts[0]
        for part in parts[1:]:
            union = union.union(part)
        return union

    def _date(self, value: str | None) -> datetime | None:
        if not value:
            return None

        return datetime.fromisoformat(value)
