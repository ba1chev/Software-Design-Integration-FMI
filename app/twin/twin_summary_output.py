from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class TwinSummaryOutput:
    """Headline figures of the twin at the time of the request. Freshness is the age of
    the last poll in minutes, the K5 indicator, and the affected people are counted
    once across overlapping outage zones, with residents on district heating
    estimated from the share of heated dwellings of each building."""

    last_poll_at: datetime | None
    freshness_minutes: float | None
    outages_by_state: dict[str, int]
    current_outages_by_kind: dict[str, int]
    affected_buildings: int
    affected_residents: int
    affected_heated_residents: int
    temperature_now_c: float | None
    temperature_min_24h_c: float | None
