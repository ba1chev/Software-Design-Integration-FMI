from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class PlanWindow:
    """A slot of working hours for a planned repair, the mildest of its day. The
    degree-hours measure how much heat people would miss, so a lower value is a
    better window, and the planned repairs already on the map at the same time warn
    of a second cut in the same place or of crews that are busy elsewhere."""

    starts_at: datetime
    ends_at: datetime
    temperature_c: float
    # Hours x degrees below 18 °C in the window.
    degree_hours: float
    # False when the heating is off anyway.
    heating_needed: bool
    # Planned repairs on the map in the window.
    conflicts: list[str]
