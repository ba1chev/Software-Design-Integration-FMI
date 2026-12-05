from pathlib import Path
from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class CollectToploOutput:
    """Result of one poll of the toplo.bg map: when it ran, how many records were
    published and whether they differ from the previous poll. The snapshot is the file
    written for a change and None when nothing changed, while error holds the message
    of a failed poll."""

    polled_at: datetime
    records: int
    changed: bool
    snapshot: Path | None = None
    error: str | None = None
