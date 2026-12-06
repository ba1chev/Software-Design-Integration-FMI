from sqlalchemy import text
from sqlalchemy.orm import Session

from app.twin.twin_state import TwinState
from app.twin.twin_config import DISTRICT_SIMPLIFY, DISTRICTS_QUERY, GEOJSON_PRECISION
from app.twin.twin_config import HEATLESS_STATES, NETWORK_QUERY, OUTAGES_QUERY
from app.twin.twin_config import OUTAGE_ROWS_QUERY, RISK_QUERY, TIMELINE_QUERY


class TwinLayers:
    """Builds the map layers of the twin as GeoJSON text directly in PostGIS: the
    outages in the requested states, the districts with the people without heating,
    the pipes of the network, the risk cells and the outages of the last days for
    the replay. The text is passed to the client unchanged, so large layers are
    never parsed and serialized again in Python; the outages also come as plain
    rows for the CSV export."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def outages(self, states: list[TwinState]) -> str:
        params = {"states": [str(state) for state in states]}
        return self._geojson(OUTAGES_QUERY, params)

    def outage_rows(self, states: list[TwinState]) -> list[dict]:
        params = {"states": [str(state) for state in states]}
        rows = self._session.execute(text(OUTAGE_ROWS_QUERY), params).mappings()
        return [dict(row) for row in rows]

    def timeline(self, days: int) -> str:
        return self._geojson(TIMELINE_QUERY, {"days": days})

    def districts(self) -> str:
        params = {
            "heatless_states": list(HEATLESS_STATES),
            "tolerance": DISTRICT_SIMPLIFY
        }
        return self._geojson(DISTRICTS_QUERY, params)

    def network(self) -> str:
        return self._geojson(NETWORK_QUERY, {})

    def risk(self) -> str:
        return self._geojson(RISK_QUERY, {})

    def _geojson(self, query: str, params: dict) -> str:
        params = {**params, "precision": GEOJSON_PRECISION}
        return self._session.execute(text(query), params).scalar_one()
