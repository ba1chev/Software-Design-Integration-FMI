from sqlalchemy import text
from sqlalchemy.orm import Session

from app.twin.twin_config import MODELS_QUERY
from app.twin.twin_model_run import TwinModelRun


class TwinModels:
    """Reads the latest training run of every model from the model_runs table. The
    history of runs stays in the table, while the dashboard needs only the newest one
    per model, and a model that was never trained is simply missing from the list
    instead of being reported with empty figures."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def latest(self) -> list[TwinModelRun]:
        rows = self._session.execute(text(MODELS_QUERY)).mappings()
        return [TwinModelRun(**row) for row in rows]
