import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from db.db_models import ModelRun
from app.model.model_restoration.model_restoration_input import ModelRestorationInput
from app.model.model_restoration.model_restoration_output import ModelRestorationOutput
from app.model.model_restoration.model_restoration_config import MIN_EVALUATED
from app.model.model_restoration.model_restoration_config import OUTAGES_QUERY
from app.model.model_restoration.model_restoration_config import PRECISE_GAP_HOURS
from app.model.model_restoration.model_restoration_config import PRIOR_OUTAGES
from app.model.model_restoration.model_restoration_estimator import (
    ModelRestorationEstimator
)


class ModelRestoration:
    """Runs the restoration model end to end: loads the restored outages with a known
    restoration time, evaluates K2 against the announced time and records the ratios
    of every kind. The outage_status view reads the latest ratios, so the map shows
    the predicted restoration next to the announced one."""

    def __init__(self, session: Session, estimator: ModelRestorationEstimator) -> None:
        self._session = session
        self._estimator = estimator

    def run(self, input: ModelRestorationInput) -> ModelRestorationOutput:
        outages = pd.read_sql(
            text(OUTAGES_QUERY), self._session.connection(),
            params={"gap": PRECISE_GAP_HOURS}
        )
        for column in ("started_at", "restored_at"):
            outages[column] = pd.to_datetime(outages[column], utc=True)
        outages = outages[outages["restored_at"] < pd.Timestamp(input.now)]

        evaluation = self._estimator.evaluate(outages)
        ratios = self._estimator.fit(outages)
        run = ModelRun(
            model="restoration",
            trained_at=input.now,
            metrics={
                **evaluation, "ratios": ratios, "outages": len(outages),
                "min_evaluated": MIN_EVALUATED,
                "by_kind": {
                    str(kind): int(n)
                    for kind, n in outages["kind"].value_counts().items()
                }
            },
            params={
                "precise_gap_hours": PRECISE_GAP_HOURS,
                "prior_outages": PRIOR_OUTAGES, "min_evaluated": MIN_EVALUATED
            }
        )
        self._session.add(run)
        self._session.commit()

        return ModelRestorationOutput(
            run_id=run.id, outages=len(outages), evaluated=evaluation["evaluated"],
            ratios=ratios, mae_model=evaluation["mae_model"],
            mae_announced=evaluation["mae_announced"], k2=evaluation["k2"]
        )
