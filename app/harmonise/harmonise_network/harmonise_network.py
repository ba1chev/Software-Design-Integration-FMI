from db.db_models import NetworkSegment
from app.harmonise.harmonise_network.harmonise_network_config import LEGEND_KINDS
from app.harmonise import HarmoniseBase, HarmoniseFileInput, HarmoniseGeometry
from app.harmonise import HarmoniseGeoJSONReader, HarmoniseOutput, HarmoniseWriter


class HarmoniseNetwork(HarmoniseBase[
    HarmoniseFileInput, HarmoniseOutput
]):
    """Loads the heating network of the 2009 master plan from the Sofiaplan dataset
    into the network_segments table. The legend of each line decides its kind, hot
    water, steam or a planned pipeline, and the boundary lines of the supply areas in
    the same dataset are skipped because they are not pipes."""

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
            # The legend reads like "01.Топлопрености мрежи".
            kind = LEGEND_KINDS.get(str(properties.get("leg", "")).split(".")[0])
            geom = self._geometry.multilinestring(self._reader.geometry(feature))
            if kind is None or geom is None:
                skipped += 1
                continue

            rows.append({
                "id": properties["id"],
                "kind": kind,
                "length_m": properties["length_m"],
                "geom": geom
            })

        rows_written = self._writer.upsert(NetworkSegment, rows)
        return HarmoniseOutput(rows=rows_written, skipped=skipped)
