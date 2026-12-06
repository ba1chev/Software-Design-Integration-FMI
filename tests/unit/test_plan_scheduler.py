import pandas as pd

from app.plan import PlanScheduler


def forecast(temperatures_by_day: list[list[float]]) -> pd.DataFrame:
    # Hourly forecast from 00:00 Sofia time of the
    # first day, one list of 24 values per day.
    start = pd.Timestamp("2026-12-07", tz="Europe/Sofia")
    values = [t for day in temperatures_by_day for t in day]
    hours = pd.date_range(start, periods=len(values), freq="h").tz_convert("UTC")
    return pd.DataFrame({"hour": hours, "temperature_c": values})


def day(base: float, warm_from: int, warm_to: int, warm: float) -> list[float]:
    return [warm if warm_from <= hour < warm_to else base for hour in range(24)]


def no_outages() -> pd.DataFrame:
    return pd.DataFrame(columns=["id", "starts_at", "expected_until"])


def test_each_day_gets_its_mildest_working_slot_and_mild_days_rank_first():
    frame = forecast([day(-5, 12, 16, 2), day(0, 9, 13, 10)])

    windows = PlanScheduler().windows(frame, no_outages(), hours=4)

    assert [w.starts_at.isoformat() for w in windows] == [
        "2026-12-08T07:00:00+00:00", "2026-12-07T10:00:00+00:00"
    ]
    assert windows[0].temperature_c == 10 and windows[0].degree_hours == 32
    assert windows[1].degree_hours == 64
    assert all(w.heating_needed for w in windows)


def test_slots_stay_within_the_working_day():
    # The warmest hours are in the night.
    windows = PlanScheduler().windows(forecast([day(0, 0, 6, 15)]), no_outages(), hours=8)

    assert windows[0].starts_at.isoformat() == "2026-12-07T06:00:00+00:00"
    assert windows[0].ends_at.isoformat() == "2026-12-07T14:00:00+00:00"


def test_a_warm_day_needs_no_heating():
    windows = PlanScheduler().windows(forecast([[20.0] * 24]), no_outages(), hours=8)

    assert windows[0].degree_hours == 0 and not windows[0].heating_needed


def test_outages_on_the_map_during_a_window_are_listed():
    outages = pd.DataFrame({
        "id": ["open", "before", "during"],
        "starts_at": pd.to_datetime([
            "2026-12-06T00:00Z", "2026-12-06T00:00Z", "2026-12-07T09:00Z"
        ]),
        "expected_until": pd.to_datetime([None, "2026-12-07T05:00Z", "2026-12-07T10:00Z"])
    })

    windows = PlanScheduler().windows(forecast([[0.0] * 24]), outages, hours=8)

    assert windows[0].conflicts == ["during", "open"]


def test_without_a_forecast_there_are_no_windows():
    empty = pd.DataFrame(columns=["hour", "temperature_c"])

    assert PlanScheduler().windows(empty, no_outages(), hours=8) == []
