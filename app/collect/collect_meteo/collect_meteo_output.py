from pathlib import Path
from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class CollectMeteoOutput:
    """Result of one download of the hourly weather: when it was fetched, the path of
    the saved response and the number of hours in it, past and forecast together. The
    fetch time separates the observed hours from the forecast ones during the
    harmonisation, and error holds the reason of a failed download."""

    fetched_at: datetime
    path: Path | None
    hours: int
    error: str | None = None
