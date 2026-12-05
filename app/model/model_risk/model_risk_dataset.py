import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.model.model_risk.model_risk_data import ModelRiskData
from app.model.model_risk.model_risk_config import CELL_SIZE, GRID_QUERY, METRIC_SRID
from app.model.model_risk.model_risk_config import OUTAGES_QUERY, STATIC_QUERY


class ModelRiskDataset:
    """Prepares the data of the risk model in PostGIS. It lays the 500 m grid over the
    dwellings on district heating, which adds only missing cells, and loads the static
    features of the cells and the located accidents and repairs into data frames for
    the feature builder."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def build_grid(self) -> None:
        self._session.execute(text(GRID_QUERY), self._params())
        self._session.commit()

    def load(self) -> ModelRiskData:
        connection = self._session.connection()
        cells = pd.read_sql(text(STATIC_QUERY), connection, params=self._params())
        outages = pd.read_sql(text(OUTAGES_QUERY), connection, params=self._params())
        outages["started_at"] = pd.to_datetime(outages["started_at"], utc=True)
        return ModelRiskData(cells=cells, outages=outages)

    def _params(self) -> dict[str, int]:
        return {"size": CELL_SIZE, "srid": METRIC_SRID}
