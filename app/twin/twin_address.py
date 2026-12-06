from typing import Any
from dataclasses import dataclass


@dataclass(frozen=True)
class TwinAddress:
    """One census address found by the address lookup, with what a resident asks
    about it: the outages on the map that cover it, with the announced and the
    predicted restoration, and the risk of its cell. The residents on district
    heating are estimated from the share of its heated dwellings."""

    id: int
    street: str | None
    number: str | None
    district: str | None
    residents: int | None
    heated_residents: int | None
    built_year: int | None
    longitude: float
    latitude: float
    # Published, active and overdue outages here.
    outages: list[dict[str, Any]]
    risk_percentile: float | None
