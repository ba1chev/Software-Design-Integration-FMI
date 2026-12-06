import math

import pandas as pd

from app.model.model_risk import ModelRiskFeatures
from app.model.model_risk.model_risk_data import ModelRiskData
from app.model.model_risk.model_risk_evaluator import ModelRiskEvaluator
from app.model.model_risk.model_risk_config import NEVER_DAYS

AT = pd.Timestamp("2026-01-01", tz="UTC")


def data(outages: list[tuple[str, str, int, int]]) -> ModelRiskData:
    cells = pd.DataFrame({"id": ["0_0", "1_1", "5_5"], "i": [0, 1, 5], "j": [0, 1, 5]})
    frame = pd.DataFrame(outages, columns=["kind", "started_at", "i", "j"])
    frame["started_at"] = pd.to_datetime(frame["started_at"], utc=True)
    return ModelRiskData(cells=cells, outages=frame)


def test_history_decays_by_half_in_a_year_and_reaches_the_neighbours():
    cells = ModelRiskFeatures().snapshot(data([
        ("accident", "2025-01-01", 0, 0),
        ("repairs", "2025-12-31", 0, 0)
    ]), AT).set_index("id")

    assert math.isclose(cells.loc["0_0", "accidents_decayed"], 0.5)
    assert math.isclose(cells.loc["1_1", "neighbour_accidents_decayed"], 0.5)
    assert cells.loc["0_0", "neighbour_accidents_decayed"] == 0
    assert cells.loc["0_0", "repairs_decayed"] > 0.99
    assert cells.loc["0_0", "days_since_accident"] == 365
    assert cells.loc["5_5", "days_since_accident"] == NEVER_DAYS


def test_features_never_see_outages_after_the_moment():
    cells = ModelRiskFeatures().snapshot(
        data([("accident", "2026-02-01", 0, 0)]), AT
    ).set_index("id")

    assert cells.loc["0_0", "accidents_decayed"] == 0
    assert cells.loc["0_0", "days_since_accident"] == NEVER_DAYS


def test_label_marks_the_cells_with_an_accident_in_the_window():
    risk = data([("accident", "2026-02-01", 1, 1), ("repairs", "2026-02-01", 0, 0)])
    features = ModelRiskFeatures()
    cells = features.snapshot(risk, AT)

    label = features.label(risk, cells, AT, AT + pd.DateOffset(months=3))

    assert label.tolist() == [False, True, False]


def test_panel_lays_quarters_back_from_the_end():
    panel = ModelRiskFeatures().panel(data([("accident", "2022-05-01", 0, 0)]), AT)

    assert panel["period"].nunique() == 16
    assert panel["period"].max() == AT - pd.DateOffset(months=3)
    hits = panel[panel["label"]]
    assert hits["period"].tolist() == [pd.Timestamp("2022-04-01", tz="UTC")]


def test_k3_is_the_share_of_accidents_in_the_riskiest_fifth():
    scores = pd.Series(range(10), index=[f"c{i}" for i in range(10)], dtype=float)
    evaluator = ModelRiskEvaluator()

    # The top fifth of ten cells is c9 and c8; an
    # accident outside every cell is a miss.
    assert evaluator.hit_rate(scores, ["c9", "c8", "c1", None]) == 0.5
    assert math.isnan(evaluator.hit_rate(scores, []))
