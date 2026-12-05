from db.db_models import District
from app.harmonise import HarmoniseBase, HarmoniseFileInput, HarmoniseGeometry
from app.harmonise import HarmoniseGeoJSONReader, HarmoniseOutput, HarmoniseWriter


class HarmoniseDistricts(HarmoniseBase[
    HarmoniseFileInput, HarmoniseOutput
]):
    """Loads the 24 districts of Sofia from the Sofiaplan dataset into the districts
    table. The two-digit district number becomes the key, the upper-case name is
    converted to title case for display, and the boundary is stored as a multipolygon
    in WGS 84 as published."""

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
            geom = self._geometry.multipolygon(self._reader.geometry(feature))
            if geom is None:
                skipped += 1
                continue

            rows.append({
                "code": properties["obns_num"],
                "name": properties["obns_cyr"].title(),
                "geom": geom
            })

        rows_written = self._writer.upsert(District, rows)
        return HarmoniseOutput(rows=rows_written, skipped=skipped)
