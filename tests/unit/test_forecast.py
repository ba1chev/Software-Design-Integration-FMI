import math
from datetime import date

import pandas as pd

from app.plan import PlanModel
from app.forecast import ForecastBacktest, ForecastData, ForecastModel

AT = pd.Timestamp("2026-12-06T10:00", tz="UTC")


def data(per_day: int, days: int = 120, temperatures: dict | None = None) -> ForecastData:
    # A steady number of accidents every day before
    # the moment, at noon.
    starts = pd.date_range(AT.normalize() - pd.Timedelta(days=days), AT, freq="D")
    accidents = pd.Series(
        [start + pd.Timedelta(hours=12) for start in starts for _ in range(per_day)]
    )
    accidents = accidents[accidents < AT]
    return ForecastData(accidents=accidents, temperatures=pd.Series(temperatures or {}))


def test_level_is_the_mean_of_the_last_90_days():
    model = ForecastModel(PlanModel())

    assert math.isclose(model.level(data(2).accidents, AT), 2.0)
    assert model.naive(data(2).accidents, AT) == 14


def test_cold_days_raise_the_forecast():
    model = ForecastModel(PlanModel())
    cold = {date(2026, 12, 6): 5.0, date(2026, 12, 7): -10.0}

    expected = model.expected(data(1, temperatures=cold), AT)

    assert len(expected) == 7
    assert [d.date() for d in model.days(AT)][:2] == [date(2026, 12, 6), date(2026, 12, 7)]
    assert math.isclose(expected[0], 1.0) and math.isclose(expected[1], 1.5)
    assert model.temperature(data(1, temperatures=cold), model.days(AT)[2]) is None


def test_backtest_beats_the_naive_forecast_on_a_noisy_week():
    # Two accidents a day, but one quiet week makes
    # the naive forecast miss the next one.
    accidents = data(2, days=200).accidents
    quiet = (accidents >= AT - pd.Timedelta(days=30)) & (accidents < AT - pd.Timedelta(days=23))
    noisy = ForecastData(accidents=accidents[~quiet], temperatures=pd.Series(dtype=float))
    backtest = ForecastBacktest(ForecastModel(PlanModel()))

    result = backtest.evaluate(noisy, AT - pd.Timedelta(days=40), AT)

    assert result["origins"] == 34
    assert result["mae_model"] < result["mae_naive"]
    assert result["k4"] > 0.2


def test_backtest_needs_a_whole_week():
    backtest = ForecastBacktest(ForecastModel(PlanModel()))

    result = backtest.evaluate(data(1), AT - pd.Timedelta(days=3), AT)

    assert result == {"origins": 0, "mae_model": None, "mae_naive": None, "k4": None}
