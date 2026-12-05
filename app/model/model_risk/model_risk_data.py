from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ModelRiskData:
    """Inputs of the risk model loaded from PostGIS in one go: every cell with its
    static features and grid position, and every accident and repair with the cell of
    its zone and its start time. Features for any moment are derived from these two
    tables in memory, so building the training panel needs no further queries."""

    cells: pd.DataFrame
    outages: pd.DataFrame
