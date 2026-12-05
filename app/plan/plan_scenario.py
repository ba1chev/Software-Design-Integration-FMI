from typing import Annotated
from dataclasses import dataclass

from pydantic import Field


@dataclass(frozen=True)
class PlanScenario:
    """What-if scenario set by the user: the pieces of pipe replaced, an optional cold
    snap given as the daily mean temperature and the horizon in days. Without either
    change the scenario equals the base, which is what every scenario is compared
    with; the limits keep the assumptions within the range they were made for."""

    replaced: tuple[str, ...] = ()
    temperature: Annotated[float | None, Field(ge=-25, le=15)] = None
    horizon_days: Annotated[int, Field(ge=1, le=90)] = 7
