from typing import Any
from dataclasses import dataclass


@dataclass(frozen=True)
class PlanPieceOutput:
    """One piece of pipe proposed for replacement, with what it saves and why. The
    value is the expected resident-hours without heating avoided per year, and the
    risk percentile, building age and strongest factors of its cell explain where
    that value comes from, so a recommendation is never a bare ranking."""

    id: str
    segment_id: str
    cell_id: str
    district: str | None
    kind: str
    length_m: float
    # Resident-hours avoided per year (K1).
    value: float
    percentile: float
    built_year: float | None
    factors: list[dict[str, Any]]
    geometry: dict[str, Any]
