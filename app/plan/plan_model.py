import numpy as np
import pandas as pd

from app.plan.plan_impact import PlanImpact
from app.plan.plan_config import CALIBRATION_DAYS, COLD_EFFECT, COLD_NORMAL


class PlanModel:
    """Turns the risk of the cells into expected accidents and resident-hours without
    heating (K1), the common ground of the recommendations, the scenarios and the
    backtest. The risk model sets where accidents happen, the recent accidents set
    how many, and replacing pipe removes the share of risk attributed to the pipe."""

    def impact(self, accidents: pd.DataFrame, at: pd.Timestamp) -> PlanImpact:
        # Only what was known at the given moment,
        # so the backtest does not see its window.
        known = accidents[accidents["started_at"] < at]
        recent = known["started_at"] >= at - pd.Timedelta(days=CALIBRATION_DAYS)
        residents = known.loc[known["heated_residents"] > 0, "heated_residents"]
        return PlanImpact(
            residents_per_accident=float(residents.median()),
            hours_per_accident=float(known["hours"].median()),
            trunk_share=float(known["near_trunk"].mean()),
            accidents_per_day=float(recent.sum() / CALIBRATION_DAYS)
        )

    def rates(self, cells: pd.DataFrame, impact: PlanImpact, days: float,
            temperature: float | None = None) -> np.ndarray:
        # The quarterly probability becomes a Poisson
        # rate, so the cells can be summed and scaled.
        quarterly = -np.log1p(-cells["probability"].clip(upper=0.999).to_numpy())
        share = quarterly / quarterly.sum()
        return impact.accidents_per_day * days * share * self.cold(temperature)

    def cold(self, temperature: float | None) -> float:
        if temperature is None:
            return 1.0

        return 1 + COLD_EFFECT * max(0.0, COLD_NORMAL - temperature)

    def cost(self, cells: pd.DataFrame, impact: PlanImpact) -> np.ndarray:
        # Resident-hours of one accident in the cell;
        # a cell cannot lose more people than it has.
        residents = np.minimum(
            cells["heated_residents"].to_numpy(), impact.residents_per_accident
        )
        return residents * impact.hours_per_accident

    def remaining(self, cells: pd.DataFrame, pieces: pd.DataFrame,
            replaced: list[str], impact: PlanImpact) -> np.ndarray:
        # Share of the risk of every cell left after
        # the replaced pieces, in the order of cells.
        share = self.replaced_share(cells, pieces, replaced)
        return 1 - impact.trunk_share * share

    def replaced_share(self, cells: pd.DataFrame, pieces: pd.DataFrame,
            replaced: list[str]) -> np.ndarray:
        lengths = pieces[pieces["id"].isin(replaced)].groupby("cell_id")["length_m"]
        replaced_m = lengths.sum().reindex(cells["id"]).fillna(0).to_numpy()
        trunk_m = cells["trunk_m"].to_numpy()
        share = np.divide(
            replaced_m, trunk_m, out=np.zeros_like(trunk_m), where=trunk_m > 0
        )
        return np.minimum(share, 1.0)

    def values(self, cells: pd.DataFrame, pieces: pd.DataFrame, impact: PlanImpact,
            days: float) -> pd.Series:
        # Expected resident-hours a piece saves over
        # the horizon; linear, so a plan's saving is
        # the sum of the values of its pieces.
        expected = self.rates(cells, impact, days) * self.cost(cells, impact)
        per_metre = np.divide(
            expected, cells["trunk_m"].to_numpy(), out=np.zeros_like(expected),
            where=cells["trunk_m"].to_numpy() > 0
        )
        per_metre = pd.Series(per_metre, index=cells["id"])
        metres = pieces["length_m"].to_numpy()
        values = impact.trunk_share * per_metre.reindex(pieces["cell_id"]).fillna(0)
        return pd.Series(values.to_numpy() * metres, index=pieces["id"])
