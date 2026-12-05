import json

import numpy as np
import pandas as pd
from ortools.algorithms.python import knapsack_solver

from app.plan.plan_data import PlanData
from app.plan.plan_model import PlanModel
from app.plan.plan_impact import PlanImpact
from app.plan.plan_piece_output import PlanPieceOutput
from app.plan.plan_recommendation import PlanRecommendation
from app.plan.plan_config import PLAN_HORIZON_DAYS, VALUE_SCALE


class PlanRecommender:
    """Chooses the pieces of pipe to replace within a budget in kilometres. Every piece
    has a length and an expected saving of resident-hours, so the choice is a 0-1
    knapsack solved exactly with OR-Tools; the age baseline fills the same budget
    with the pipes under the oldest buildings, the usual rule without a model."""

    def __init__(self, model: PlanModel) -> None:
        self._model = model

    def recommend(self, data: PlanData, impact: PlanImpact,
            budget_km: float) -> PlanRecommendation:
        values = self._model.values(data.cells, data.pieces, impact, PLAN_HORIZON_DAYS)
        budget_m = budget_km * 1000
        chosen = self.choose(data.pieces, values, budget_m)
        oldest = self.by_age(data.cells, data.pieces, budget_m)
        rates = self._model.rates(data.cells, impact, PLAN_HORIZON_DAYS)
        base = float((rates * self._model.cost(data.cells, impact)).sum())

        return PlanRecommendation(
            budget_km=budget_km,
            base_k1=round(base),
            recommended=self._output(data, values, chosen),
            recommended_km=self._km(data.pieces, chosen),
            avoided_recommended=round(float(values[chosen].sum())),
            age=self._output(data, values, oldest),
            age_km=self._km(data.pieces, oldest),
            avoided_age=round(float(values[oldest].sum())),
            impact=impact
        )

    def choose(self, pieces: pd.DataFrame, values: pd.Series,
            budget_m: float) -> list[str]:
        if budget_m <= 0 or pieces.empty:
            return []

        solver = knapsack_solver.KnapsackSolver(
            knapsack_solver.SolverType.KNAPSACK_MULTIDIMENSION_BRANCH_AND_BOUND_SOLVER,
            "plan"
        )
        scaled = np.round(values[pieces["id"]].to_numpy() * VALUE_SCALE).astype(int)
        weights = np.ceil(pieces["length_m"].to_numpy()).astype(int)
        solver.init(scaled.tolist(), [weights.tolist()], [int(budget_m)])
        solver.solve()
        ids = pieces["id"].tolist()
        return [ids[i] for i in range(len(ids)) if solver.best_solution_contains(i)]

    def by_age(self, cells: pd.DataFrame, pieces: pd.DataFrame,
            budget_m: float) -> list[str]:
        ranks = pd.Series(-cells["built_year"].to_numpy(), index=cells["id"])
        return self.by_rank(pieces, ranks, budget_m)

    def by_rank(self, pieces: pd.DataFrame, ranks: pd.Series,
            budget_m: float) -> list[str]:
        # Baseline rule: the pieces of the highest
        # ranked cells first, unranked cells last,
        # filled greedily up to the budget.
        order = pieces.assign(rank=ranks.reindex(pieces["cell_id"]).to_numpy())
        order = order.sort_values(
            ["rank", "id"], ascending=[False, True], na_position="last"
        )
        chosen, used = [], 0.0
        for piece in order.itertuples(index=False):
            if used + piece.length_m <= budget_m:
                chosen.append(piece.id)
                used += piece.length_m
        return chosen

    def _output(self, data: PlanData, values: pd.Series,
            ids: list[str]) -> list[PlanPieceOutput]:
        cells = data.cells.set_index("id")
        pieces = data.pieces.set_index("id").loc[ids]
        output = []
        for piece_id, piece in pieces.iterrows():
            cell = cells.loc[piece["cell_id"]]
            output.append(PlanPieceOutput(
                id=str(piece_id),
                segment_id=piece["segment_id"],
                cell_id=piece["cell_id"],
                district=cell["district"],
                kind=piece["kind"],
                length_m=round(float(piece["length_m"])),
                value=round(float(values[piece_id])),
                percentile=float(cell["percentile"]),
                built_year=None if pd.isna(cell["built_year"]) else cell["built_year"],
                factors=cell["factors"],
                geometry=json.loads(piece["geometry"])
            ))
        return sorted(output, key=lambda piece: piece.value, reverse=True)

    def _km(self, pieces: pd.DataFrame, ids: list[str]) -> float:
        length = pieces.loc[pieces["id"].isin(ids), "length_m"].sum()
        return round(float(length) / 1000, 2)
