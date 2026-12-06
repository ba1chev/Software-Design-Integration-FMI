import json

import pandas as pd
import pytest

from app.plan import PlanData, PlanImpact

LINE = json.dumps({"type": "LineString", "coordinates": [[23.30, 42.70], [23.31, 42.70]]})


@pytest.fixture
def plan_data() -> PlanData:
    # Three cells: a risky one with a lot of pipe,
    # a calmer one and one without any pipe.
    cells = pd.DataFrame({
        "id": ["c1", "c2", "c3"],
        "i": [0, 1, 2],
        "j": [0, 0, 0],
        "district": ["Младост", "Дружба", None],
        "probability": [0.5, 0.2, 0.05],
        "percentile": [99.0, 70.0, 10.0],
        "factors": [[{"feature": "accidents_decayed", "value": 0.4}], [], []],
        "built_year": [1965.0, 1990.0, None],
        "heated_residents": [1000.0, 500.0, 0.0],
        "trunk_m": [1000.0, 500.0, 0.0]
    })
    pieces = pd.DataFrame({
        "id": ["p1", "p2", "p3"],
        "segment_id": ["s1", "s1", "s2"],
        "cell_id": ["c1", "c1", "c2"],
        "kind": ["hot_water", "hot_water", "steam"],
        "length_m": [600.0, 400.0, 500.0],
        "geometry": [LINE, LINE, LINE]
    })
    accidents = pd.DataFrame({
        "started_at": pd.to_datetime(["2026-11-01", "2026-11-20"], utc=True),
        "i": [0, 1], "j": [0, 0],
        "heated_residents": [300.0, 100.0],
        "hours": [48.0, 24.0],
        "near_trunk": [True, False]
    })
    return PlanData(cells=cells, pieces=pieces, accidents=accidents)


@pytest.fixture
def impact() -> PlanImpact:
    return PlanImpact(
        residents_per_accident=300.0, hours_per_accident=48.0, trunk_share=0.5,
        accidents_per_day=2.0
    )
