from sqlalchemy.orm import Session

from app.plan import Plan, PlanDataset, PlanModel, PlanRecommender, PlanSimulator


def build_plan(session: Session) -> Plan:
    model = PlanModel()
    return Plan(
        PlanDataset(session), model, PlanRecommender(model), PlanSimulator(model)
    )
