from typing import Annotated
from datetime import UTC, datetime

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Query, Response

from app.plan import PlanScenario
from app.twin import TwinCsv, TwinState
from db.db_builders import build_database
from app.plan.plan_builders import build_plan
from app.twin.twin_builders import build_twin_layers
from app.forecast.forecast_builders import build_forecast
from app.twin.twin_config import CURRENT_STATES

router = APIRouter()
# Shared database, whose get_session gives
# every request its own session.
database = build_database()

OUTAGE_COLUMNS = [
    "id", "kind", "state", "region", "name", "starts_at", "expected_until",
    "predicted_until", "restored_at", "buildings", "residents", "heated_residents",
    "addresses"
]
PIECE_COLUMNS = [
    "plan", "rank", "id", "district", "kind", "length_m", "value_k1_per_year",
    "risk_percentile", "built_year", "main_factor"
]
SCENARIO_COLUMNS = [
    "indicator", "base_mean", "base_low", "base_high", "scenario_mean",
    "scenario_low", "scenario_high"
]
FORECAST_COLUMNS = ["day", "temperature_c", "expected_accidents"]


@router.get("/export/outages.csv", response_class=Response)
def outages_csv(db: Annotated[Session, Depends(database.get_session)],
        state: Annotated[list[TwinState] | None, Query()] = None) -> Response:
    """Outages as CSV, by default the ones still on the map."""
    states = state or [TwinState(value) for value in CURRENT_STATES]
    rows = build_twin_layers(db).outage_rows(states)
    return _csv(TwinCsv().write(rows, OUTAGE_COLUMNS), "outages")


@router.get("/export/recommendations.csv", response_class=Response)
def recommendations_csv(db: Annotated[Session, Depends(database.get_session)],
        budget_km: Annotated[float, Query(gt=0, le=50)] = 10) -> Response:
    """Recommended pieces and the age plan for the same budget as CSV."""
    plan = build_plan(db).recommend(budget_km)
    rows = [
        {
            "plan": name, "rank": rank, "id": piece.id, "district": piece.district,
            "kind": piece.kind, "length_m": piece.length_m,
            "value_k1_per_year": piece.value, "risk_percentile": piece.percentile,
            "built_year": piece.built_year,
            "main_factor": piece.factors[0]["feature"] if piece.factors else None
        }
        for name, pieces in (("recommended", plan.recommended), ("age", plan.age))
        for rank, piece in enumerate(pieces, start=1)
    ]
    return _csv(TwinCsv().write(rows, PIECE_COLUMNS), f"recommendations-{budget_km:g}km")


@router.post("/export/scenario.csv", response_class=Response)
def scenario_csv(db: Annotated[Session, Depends(database.get_session)],
        scenario: PlanScenario) -> Response:
    """What-if scenario against the base as CSV: accidents and K1 with their bands."""
    simulation = build_plan(db).simulate(scenario)
    rows = [
        {
            "indicator": name,
            "base_mean": getattr(simulation.base, name).mean,
            "base_low": getattr(simulation.base, name).low,
            "base_high": getattr(simulation.base, name).high,
            "scenario_mean": getattr(simulation.result, name).mean,
            "scenario_low": getattr(simulation.result, name).low,
            "scenario_high": getattr(simulation.result, name).high
        }
        for name in ("accidents", "k1")
    ]
    return _csv(TwinCsv().write(rows, SCENARIO_COLUMNS), "scenario")


@router.get("/export/forecast.csv", response_class=Response)
def forecast_csv(db: Annotated[Session, Depends(database.get_session)]) -> Response:
    """Expected accidents of the next seven days as CSV (K4)."""
    forecast = build_forecast(db).forecast(datetime.now(UTC))
    rows = [
        {
            "day": day.day.isoformat(), "temperature_c": day.temperature_c,
            "expected_accidents": day.expected
        }
        for day in forecast.days
    ]
    return _csv(TwinCsv().write(rows, FORECAST_COLUMNS), "forecast")


def _csv(content: str, name: str) -> Response:
    # The date in the file name keeps the exports
    # of different days apart in Downloads.
    stamp = datetime.now(UTC).strftime("%Y-%m-%d")
    return Response(
        content, media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{name}-{stamp}.csv"'}
    )
