from typing import Any

from db.db_models import Address
from app.harmonise import HarmoniseBase, HarmoniseFileInput, HarmoniseGeometry
from app.harmonise import HarmoniseGeoJSONReader, HarmoniseOutput, HarmoniseWriter
from app.harmonise.harmonise_addresses.harmonise_addresses_config import (
    BUILT_YEAR_FIELD, DWELLINGS_FIELD, HEATED_DWELLINGS_FIELD, MAX_BUILT_YEAR,
    MIN_BUILT_YEAR, RESIDENTS_FIELD
)


class HarmoniseAddresses(HarmoniseBase[
    HarmoniseFileInput, HarmoniseOutput
]):
    """Loads the geocoded census addresses of Sofia from the Sofiaplan dataset into the
    addresses table, about 90 000 rows. The census codes are mapped to residents,
    dwellings, dwellings on district heating and the building year, and negative or
    placeholder values become empty instead of being counted."""

    def __init__(self, reader: HarmoniseGeoJSONReader, geometry: HarmoniseGeometry,
            writer: HarmoniseWriter) -> None:
        self._reader = reader
        self._geometry = geometry
        self._writer = writer

    def harmonise(self, input: HarmoniseFileInput) -> HarmoniseOutput:
        rows = []
        skipped = 0
        for feature in self._reader.read(input.path):
            properties = feature["properties"]
            geom = self._geometry.point(self._reader.geometry(feature))
            if geom is None:
                skipped += 1
                continue

            rows.append({
                "id": properties["id"],
                "building_id": properties.get("buildingid"),
                "district_code": properties.get("ecode_rayon"),
                "street": properties.get("nstreetnam"),
                "number": properties.get("nnumber"),
                "residents": self._count(properties.get(RESIDENTS_FIELD)),
                "dwellings": self._count(properties.get(DWELLINGS_FIELD)),
                "heated_dwellings": self._count(properties.get(HEATED_DWELLINGS_FIELD)),
                "built_year": self._year(properties.get(BUILT_YEAR_FIELD)),
                "geom": geom
            })

        rows_written = self._writer.upsert(Address, rows)
        return HarmoniseOutput(rows=rows_written, skipped=skipped)

    def _count(self, value: Any) -> int | None:
        # The census uses -1 for hidden small counts.
        if value is None or float(value) < 0:
            return None

        return int(float(value))

    def _year(self, value: Any) -> int | None:
        year = self._count(value)
        if year is None or not MIN_BUILT_YEAR <= year <= MAX_BUILT_YEAR:
            return None

        return year
