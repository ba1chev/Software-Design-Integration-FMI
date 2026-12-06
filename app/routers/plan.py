from typing import Annotated

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Query

from db.db_builders import build_database
from app.plan.plan_builders import build_plan
from app.plan import PlanRecommendation, PlanScenario, PlanSimulation, PlanWindow

router = APIRouter()
# Shared database, whose get_session gives
# every request its own session.
database = build_database()


@router.get("/recommendations")
def recommendations(db: Annotated[Session, Depends(database.get_session)],
        budget_km: Annotated[float, Query(gt=0, le=50)] = 10) -> PlanRecommendation:
    """Pieces of pipe to replace within the budget, chosen to avoid the most
    resident-hours without heating (K1), next to the age baseline for the same km."""
    return build_plan(db).recommend(budget_km)


@router.post("/scenarios")
def scenarios(db: Annotated[Session, Depends(database.get_session)],
        scenario: PlanScenario) -> PlanSimulation:
    """What-if scenario (replaced pieces, cold snap, horizon) simulated against the
    base, with the mean and the 10-90 % band of accidents and K1."""
    return build_plan(db).simulate(scenario)


@router.get("/repair-windows")
def repair_windows(db: Annotated[Session, Depends(database.get_session)],
        hours: Annotated[int, Query(ge=1, le=10)] = 8,
        district: Annotated[str | None, Query(max_length=100)] = None
        ) -> list[PlanWindow]:
    """Mildest working slots of the next seven days for a planned repair of the given
    length, ranked by the heat people would miss, with the planned repairs on the
    map at the same time (in the district, when one is given)."""
    return build_plan(db).windows(hours, district)
