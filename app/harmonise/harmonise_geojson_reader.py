import json
from typing import Any
from pathlib import Path

from shapely.geometry import shape
from shapely.errors import GEOSException
from shapely.geometry.base import BaseGeometry


class HarmoniseGeoJSONReader:
    """Reads GeoJSON as the sources publish it: a whole feature collection from a file,
    or the serialized geometry of a toplo.bg record. Geometries are returned as Shapely
    objects, and a missing, empty or degenerate geometry becomes None so that the caller
    can count the item as skipped."""

    def read(self, path: Path) -> list[dict[str, Any]]:
        return json.loads(path.read_text(encoding="utf-8"))["features"]

    def geometry(self, feature: dict[str, Any]) -> BaseGeometry | None:
        geometry = feature.get("geometry")
        if not geometry:
            return None

        # Hand-drawn zones can be degenerate, such as a
        # ring of three points; they count as missing.
        try:
            return shape(geometry)
        except (ValueError, GEOSException):
            return None

    def geometries(self, serialized: str | None) -> list[BaseGeometry]:
        if not serialized:
            return []

        data = json.loads(serialized)
        # toplo.bg stores a list of features, but a
        # collection or a bare geometry is accepted.
        if isinstance(data, dict):
            data = data.get("features", [data])
        features = [item if "geometry" in item else {"geometry": item} for item in data]
        return [g for g in map(self.geometry, features) if g is not None]
