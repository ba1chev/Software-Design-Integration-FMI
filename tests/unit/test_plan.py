import math

import numpy as np
import pandas as pd
import pytest

from app.plan import PlanModel, PlanRecommender, PlanScenario, PlanSimulator


def test_impact_uses_only_what_was_known_at_the_moment(plan_data):
    accidents = pd.concat([plan_data.accidents, pd.DataFrame({
        "started_at": pd.to_datetime(["2026-12-10"], utc=True), "i": [0], "j": [0],
        "heated_residents": [9999.0], "hours": [999.0], "near_trunk": [True]
    })], ignore_index=True)

    impact = PlanModel().impact(accidents, pd.Timestamp("2026-12-01", tz="UTC"))

    assert impact.residents_per_accident == 200
    assert impact.hours_per_accident == 36
    assert impact.trunk_share == 0.5
    assert math.isclose(impact.accidents_per_day, 2 / 90)


def test_rates_spread_the_recent_level_over_the_cells_by_risk(plan_data, impact):
    model = PlanModel()

    rates = model.rates(plan_data.cells, impact, days=10)

    assert math.isclose(rates.sum(), 20)
    assert rates[0] > rates[1] > rates[2] > 0
    # Five degrees below zero add a quarter.
    assert np.allclose(model.rates(plan_data.cells, impact, 10, -5.0), rates * 1.25)
    assert model.cold(10.0) == 1.0 and model.cold(None) == 1.0


def test_cost_is_capped_by_the_people_of_the_cell(plan_data, impact):
    cost = PlanModel().cost(plan_data.cells, impact)

    assert cost.tolist() == [300 * 48, 300 * 48, 0]


def test_replacing_all_pipe_removes_only_the_trunk_share(plan_data, impact):
    model = PlanModel()

    share = model.replaced_share(plan_data.cells, plan_data.pieces, ["p1", "p2", "p3"])
    remaining = model.remaining(plan_data.cells, plan_data.pieces, ["p1"], impact)

    assert share.tolist() == [1.0, 1.0, 0.0]
    assert remaining.tolist() == [1 - 0.5 * 0.6, 1.0, 1.0]


def test_values_add_up_to_what_replacing_a_cell_saves(plan_data, impact):
    model = PlanModel()
    cells = plan_data.cells

    values = model.values(cells, plan_data.pieces, impact, days=365)

    expected = model.rates(cells, impact, 365) * model.cost(cells, impact)
    assert math.isclose(values["p1"] + values["p2"], 0.5 * expected[0])
    assert math.isclose(values["p1"] / values["p2"], 600 / 400)


def test_knapsack_beats_the_greedy_choice():
    pieces = pd.DataFrame({"id": ["a", "b", "c"], "length_m": [600.0, 500.0, 500.0]})
    values = pd.Series([70.0, 55.0, 55.0], index=["a", "b", "c"])
    recommender = PlanRecommender(PlanModel())

    # Greedy by value takes A and then nothing fits;
    # B and C together save more for the same km.
    assert sorted(recommender.choose(pieces, values, 1000)) == ["b", "c"]
    assert recommender.choose(pieces, values, 0) == []


def test_age_baseline_fills_the_budget_from_the_oldest_cells(plan_data):
    recommender = PlanRecommender(PlanModel())

    chosen = recommender.by_age(plan_data.cells, plan_data.pieces, 1000)

    assert chosen == ["p1", "p2"]


def test_recommendation_stays_within_the_budget_and_explains_every_piece(
        plan_data, impact):
    recommendation = PlanRecommender(PlanModel()).recommend(plan_data, impact, 1.0)

    assert recommendation.recommended_km <= 1.0
    assert recommendation.avoided_recommended >= recommendation.avoided_age
    values = [piece.value for piece in recommendation.recommended]
    assert values == sorted(values, reverse=True)
    first = recommendation.recommended[0]
    assert first.district == "Младост" and first.geometry["type"] == "LineString"


def test_scenario_without_changes_equals_the_base(plan_data, impact):
    simulation = PlanSimulator(PlanModel()).simulate(plan_data, impact, PlanScenario())

    assert simulation.result == simulation.base
    assert simulation.replaced_km == 0 and simulation.cold_multiplier == 1
    # Two accidents a day for a week.
    assert simulation.base.accidents.mean == pytest.approx(14, abs=0.5)
    assert simulation.base.accidents.low <= 14 <= simulation.base.accidents.high


def test_scenarios_are_repeatable_and_move_the_right_way(plan_data, impact):
    simulator = PlanSimulator(PlanModel())
    cold = PlanScenario(temperature=-10.0)
    replaced = PlanScenario(replaced=("p1", "p2"))

    assert simulator.simulate(plan_data, impact, cold) == simulator.simulate(
        plan_data, impact, cold
    )
    assert simulator.simulate(plan_data, impact, cold).result.k1.mean > (
        simulator.simulate(plan_data, impact, PlanScenario()).result.k1.mean
    )
    fewer = simulator.simulate(plan_data, impact, replaced)
    assert fewer.result.k1.mean < fewer.base.k1.mean
    assert fewer.replaced_km == 1.0
