from shapely import make_valid, union_all
from geoalchemy2.elements import WKBElement
from geoalchemy2.shape import from_shape
from shapely.geometry.base import BaseGeometry
from shapely.geometry import LineString, MultiLineString, MultiPolygon, Point, Polygon

from db.db_models.db_models_config import SRID


class HarmoniseGeometry:
    """Converts source geometries to the single geometry type of each table column:
    multipolygons for districts and outages, multilinestrings for the network and
    points for the addresses. Invalid polygons are repaired first, and a geometry with
    no part of the wanted type becomes None, which the caller counts as skipped."""

    def multipolygon(self, geometry: BaseGeometry | None) -> WKBElement | None:
        if geometry is None:
            return None

        # Hand-drawn outage polygons can touch or
        # cross themselves, which PostGIS rejects.
        parts = self._parts(make_valid(geometry), Polygon)
        return self._element(MultiPolygon(parts)) if parts else None

    def union(self, parts: list[BaseGeometry]) -> BaseGeometry | None:
        if not parts:
            return None

        # Each part is repaired first, because one
        # invalid polygon makes the union fail.
        return union_all([make_valid(part) for part in parts])

    def multilinestring(self, geometry: BaseGeometry | None) -> WKBElement | None:
        if geometry is None:
            return None

        parts = self._parts(geometry, LineString)
        return self._element(MultiLineString(parts)) if parts else None

    def point(self, geometry: BaseGeometry | None) -> WKBElement | None:
        if geometry is None:
            return None

        # Census addresses are one-point multipoints.
        parts = self._parts(geometry, Point)
        return self._element(parts[0]) if parts else None

    def _parts(self, geometry: BaseGeometry, kind: type) -> list:
        if geometry.is_empty:
            return []
        if isinstance(geometry, kind):
            return [geometry]
        if hasattr(geometry, "geoms"):
            return [p for g in geometry.geoms for p in self._parts(g, kind)]

        return []

    def _element(self, geometry: BaseGeometry) -> WKBElement:
        return from_shape(geometry, srid=SRID)
