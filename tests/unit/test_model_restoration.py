import math

import pandas as pd

from app.model.model_restoration import ModelRestorationEstimator
from app.model.model_restoration.model_restoration_config import MIN_EVALUATED
from app.model.model_restoration.model_restoration_config import PRIOR_OUTAGES


def outages(rows: list[tuple[str, float, float]], start: str = "2026-12-01") -> pd.DataFrame:
    # One outage a day, restored after its actual
    # duration; columns as the query returns them.
    started = pd.date_range(start, periods=len(rows), freq="D", tz="UTC")
    frame = pd.DataFrame(rows, columns=["kind", "announced_hours", "actual_hours"])
    frame["started_at"] = started
    frame["restored_at"] = started + pd.to_timedelta(frame["actual_hours"], unit="h")
    return frame


def test_without_data_no_kind_gets_a_ratio():
    estimator = ModelRestorationEstimator()
    frame = outages([("accident", 10, 0)])

    assert estimator.fit(outages([])) == {}
    # Without a ratio the announced time is kept.
    assert estimator.predict(frame, {}).tolist() == [10]


def test_ratio_moves_to_the_data_as_outages_accumulate():
    estimator = ModelRestorationEstimator()
    # Accidents last twice as long as announced.
    few = estimator.fit(outages([("accident", 10, 20)] * 2))["accident"]
    many = estimator.fit(outages([("accident", 10, 20)] * 200))["accident"]

    assert math.isclose(few, round(2 ** (2 / (2 + PRIOR_OUTAGES)), 3))
    assert 1 < few < many < 2
    assert many > 1.9


def test_prediction_scales_the_announced_duration_by_kind():
    frame = outages([("accident", 10, 0), ("repairs", 8, 0), ("unknown", 5, 0)])

    predicted = ModelRestorationEstimator().predict(
        frame, {"accident": 2.0, "repairs": 0.5}
    )

    assert predicted.tolist() == [20, 4, 5]


def test_evaluation_never_sees_the_outage_it_predicts():
    # The first outage has nothing before it, so it
    # is predicted with the announced time.
    estimator = ModelRestorationEstimator()
    result = estimator.evaluate(outages([("accident", 10, 20), ("accident", 10, 20)]))

    first_error = 10
    second_error = 20 - 10 * 2 ** (1 / (1 + PRIOR_OUTAGES))
    assert result["evaluated"] == 2
    # The ratio is stored with three decimals.
    assert math.isclose(result["mae_model"], (first_error + second_error) / 2, abs_tol=0.02)
    assert result["mae_announced"] == 10
    # Too few outages to report K2.
    assert result["k2"] is None


def test_k2_is_reported_once_enough_outages_are_evaluated():
    frame = outages([("accident", 10, 20)] * (MIN_EVALUATED + 10))

    result = ModelRestorationEstimator().evaluate(frame)

    assert result["k2"] is not None and 0 < result["k2"] < 1
