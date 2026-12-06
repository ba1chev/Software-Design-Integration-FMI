import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.forecast.forecast_data import ForecastData
from app.plan.plan_config import TIMEZONE
from app.forecast.forecast_config import ACCIDENTS_QUERY, TEMPERATURES_QUERY


class ForecastDataset:
    """Loads the data of the accident forecast from PostGIS: the start time of every
    accident and the daily mean temperatures. The days are Sofia days, so a forecast
    day lines up with the calendar of the people reading it."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def load(self) -> ForecastData:
        connection = self._session.connection()
        accidents = pd.read_sql(text(ACCIDENTS_QUERY), connection)
        temperatures = pd.read_sql(
            text(TEMPERATURES_QUERY), connection, params={"timezone": TIMEZONE}
        )
        return ForecastData(
            accidents=pd.to_datetime(accidents["started_at"], utc=True),
            temperatures=pd.Series(
                temperatures["temperature_c"].to_numpy(),
                index=pd.to_datetime(temperatures["day"]).dt.date
            )
        )
