from typing import Annotated

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Query

from db.db_builders import build_database
from app.plan.plan_builders import build_plan
from app.plan import PlanRecommendation, PlanScenario, PlanSimulation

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
