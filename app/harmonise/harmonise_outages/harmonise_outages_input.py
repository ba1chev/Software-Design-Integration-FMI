from pathlib import Path
from dataclasses import dataclass


@dataclass(frozen=True)
class HarmoniseOutagesInput:
    """Immutable input of the outage harmonisation: the folder of the toplo.bg
    collector with its poll log and snapshots. The whole folder is read on every run,
    because the first and last time a record was seen can only be rebuilt from the
    complete sequence of polls."""

    raw_dir: Path
