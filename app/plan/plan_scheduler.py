import pandas as pd

from app.plan.plan_window import PlanWindow
from app.plan.plan_config import HEATING_BASE_C, HEATING_LIMIT_C, WINDOWS_SHOWN
from app.plan.plan_config import TIMEZONE, WORK_END_HOUR, WORK_START_HOUR


class PlanScheduler:
    """Finds windows for planned repairs in the hourly temperature forecast. Every
    working day gets its mildest slot of the given length, and the days are ranked
    by the heat people would miss, so the operator can move a repair from a frosty
    morning to a mild afternoon of the same week."""

    def windows(self, forecast: pd.DataFrame, outages: pd.DataFrame,
            hours: int) -> list[PlanWindow]:
        if forecast.empty:
            return []

        local = forecast.assign(hour=forecast["hour"].dt.tz_convert(TIMEZONE))
        best = []
        for _, day in local.groupby(local["hour"].dt.date):
            slot = self._best_slot(day.set_index("hour")["temperature_c"], hours)
            if slot is not None:
                best.append(self._window(slot, outages, day["temperature_c"].mean()))
        best.sort(key=lambda window: (window.degree_hours, window.starts_at))
        return best[:WINDOWS_SHOWN]

    def _best_slot(self, temperatures: pd.Series, hours: int) -> pd.Series | None:
        # Slots start on the hour and end by the end
        # of the working day; the hours must all be
        # in the forecast.
        work = temperatures[
            (temperatures.index.hour >= WORK_START_HOUR)
            & (temperatures.index.hour < WORK_END_HOUR)
        ]
        slots = [work.iloc[i:i + hours] for i in range(len(work) - hours + 1)]
        slots = [s for s in slots if s.index[-1] - s.index[0] == pd.Timedelta(hours=hours - 1)]
        if not slots:
            return None

        return min(slots, key=self._degree_hours)

    def _window(self, slot: pd.Series, outages: pd.DataFrame,
            day_mean: float) -> PlanWindow:
        starts = slot.index[0].tz_convert("UTC").to_pydatetime()
        ends = (slot.index[-1] + pd.Timedelta(hours=1)).tz_convert("UTC").to_pydatetime()
        return PlanWindow(
            starts_at=starts, ends_at=ends,
            temperature_c=round(float(slot.mean()), 1),
            degree_hours=round(self._degree_hours(slot), 1),
            heating_needed=bool(day_mean < HEATING_LIMIT_C),
            conflicts=self._conflicts(outages, starts, ends)
        )

    def _conflicts(self, outages: pd.DataFrame, starts, ends) -> list[str]:
        # An outage without an announced end is taken
        # to last until it is closed.
        if outages.empty:
            return []

        until = outages["expected_until"]
        overlap = (outages["starts_at"] < ends) & (until.isna() | (until > starts))
        return sorted(outages.loc[overlap, "id"].astype(str))

    def _degree_hours(self, slot: pd.Series) -> float:
        return float((HEATING_BASE_C - slot).clip(lower=0).sum())
