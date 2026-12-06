from sqlalchemy.orm import Session

from app.plan import Plan, PlanDataset, PlanModel, PlanRecommender, PlanScheduler
from app.plan import PlanSimulator


def build_plan(session: Session) -> Plan:
    model = PlanModel()
    return Plan(
        PlanDataset(session), model, PlanRecommender(model), PlanSimulator(model),
        PlanScheduler()
    )
