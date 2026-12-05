from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class PlanData:
    """Inputs of the recommendations and the scenarios loaded from PostGIS in one go:
    the scored cells with their people and pipe length, the replacement pieces with
    their map geometry and every located accident with its cost. Everything else is
    derived in memory, so one request needs three queries."""

    cells: pd.DataFrame
    pieces: pd.DataFrame
    accidents: pd.DataFrame
