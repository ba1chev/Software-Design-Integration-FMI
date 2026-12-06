import pandas as pd
from sqlalchemy import delete, text
from sqlalchemy.orm import Session

from db.db_models import PlanPiece
from app.plan.plan_data import PlanData
from app.plan.plan_config import ACCIDENTS_QUERY, CELLS_QUERY, MIN_PIECE_M
from app.plan.plan_config import PIECES_QUERY, PIECES_SELECT, TRUNK_DISTANCE_M
from app.plan.plan_config import DISTRICT_OUTAGES_QUERY, FORECAST_HOURS_QUERY
from app.twin.twin_config import CURRENT_STATES
from app.model.model_risk.model_risk_config import CELL_SIZE, METRIC_SRID


class PlanDataset:
    """Prepares the data of the recommendations and the scenarios in PostGIS. It cuts
    the network into pieces at the borders of the risk cells, which is rebuilt after
    every scoring, and loads the cells, the pieces and the located accidents into
    data frames for the planning model, as well as the temperature forecast and the
    outages on the map for the repair windows."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def build_pieces(self) -> int:
        self._session.execute(delete(PlanPiece))
        result = self._session.execute(text(PIECES_QUERY), self._params())
        self._session.commit()
        return result.rowcount

    def load(self) -> PlanData:
        connection = self._session.connection()
        params = {
            **self._params(), "min_length": MIN_PIECE_M,
            "trunk_distance": TRUNK_DISTANCE_M
        }
        cells = pd.read_sql(text(CELLS_QUERY), connection, params=params)
        pieces = pd.read_sql(text(PIECES_SELECT), connection, params=params)
        accidents = pd.read_sql(text(ACCIDENTS_QUERY), connection, params=params)
        accidents["started_at"] = pd.to_datetime(accidents["started_at"], utc=True)
        return PlanData(cells=cells, pieces=pieces, accidents=accidents)

    def forecast_hours(self, days: int) -> pd.DataFrame:
        forecast = pd.read_sql(
            text(FORECAST_HOURS_QUERY), self._session.connection(), params={"days": days}
        )
        forecast["hour"] = pd.to_datetime(forecast["hour"], utc=True)
        return forecast

    def district_outages(self, district: str | None) -> pd.DataFrame:
        params = {"states": list(CURRENT_STATES), "district": district}
        outages = pd.read_sql(
            text(DISTRICT_OUTAGES_QUERY), self._session.connection(), params=params
        )
        for column in ("starts_at", "expected_until"):
            outages[column] = pd.to_datetime(outages[column], utc=True)
        return outages

    def _params(self) -> dict[str, int]:
        return {"size": CELL_SIZE, "srid": METRIC_SRID}
