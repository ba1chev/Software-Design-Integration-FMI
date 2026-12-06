from sqlalchemy.orm import Session

from app.plan import PlanModel
from app.forecast import Forecast, ForecastBacktest, ForecastDataset, ForecastModel


def build_forecast(session: Session) -> Forecast:
    model = ForecastModel(PlanModel())
    return Forecast(session, ForecastDataset(session), model, ForecastBacktest(model))
