from pathlib import Path
from dataclasses import dataclass

from app.collect.collect_archive.collect_archive_config import DELAY_SECONDS


@dataclass(frozen=True)
class CollectArchiveInput:
    """Immutable options for backfilling the toplo.bg history from the Wayback Machine:
    the page whose captures are read, the folder of the raw data, the pause between
    two captures and the HTTP timeout. Only captures newer than the last stored one
    are fetched, so a repeated run costs a single index request."""

    url: str
    raw_dir: Path
    delay: float = DELAY_SECONDS
    timeout: float = 60.0
