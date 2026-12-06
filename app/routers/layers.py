from typing import Annotated

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Query, Response

from app.twin import TwinState
from db.db_builders import build_database
from app.twin.twin_builders import build_twin_layers
from app.twin.twin_config import CURRENT_STATES, TIMELINE_DAYS, TIMELINE_MAX_DAYS

router = APIRouter()
# Shared database, whose get_session gives
# every request its own session.
database = build_database()

GEOJSON = "application/geo+json"
DEFAULT_STATES = [TwinState(state) for state in CURRENT_STATES]


@router.get("/outages", response_class=Response)
def outages(db: Annotated[Session, Depends(database.get_session)],
        state: Annotated[list[TwinState] | None, Query()] = None) -> Response:
    """Outages as GeoJSON, by default the ones still on the map (published, active
    and overdue); pass state=restored for the history."""
    states = state or DEFAULT_STATES
    return Response(build_twin_layers(db).outages(states), media_type=GEOJSON)


@router.get("/timeline", response_class=Response)
def timeline(db: Annotated[Session, Depends(database.get_session)],
        days: Annotated[int, Query(ge=1, le=TIMELINE_MAX_DAYS)] = TIMELINE_DAYS) -> Response:
    """Outages of the last days before the last poll as GeoJSON, each with when it
    started and ended (null while it lasts), for the replay on the map; the window
    is in the from and to members of the collection."""
    return Response(build_twin_layers(db).timeline(days), media_type=GEOJSON)


@router.get("/districts", response_class=Response)
def districts(db: Annotated[Session, Depends(database.get_session)]) -> Response:
    """Districts as GeoJSON with their population and the people without heating."""
    return Response(build_twin_layers(db).districts(), media_type=GEOJSON)


@router.get("/network", response_class=Response)
def network(db: Annotated[Session, Depends(database.get_session)]) -> Response:
    """Pipes of the heating network (2009 master plan) as GeoJSON."""
    return Response(build_twin_layers(db).network(), media_type=GEOJSON)


@router.get("/risk", response_class=Response)
def risk(db: Annotated[Session, Depends(database.get_session)]) -> Response:
    """Risk cells (500 m) as GeoJSON with their percentile, whether they are in the
    riskiest 20 % (K3) and the factors that explain the score."""
    return Response(build_twin_layers(db).risk(), media_type=GEOJSON)
