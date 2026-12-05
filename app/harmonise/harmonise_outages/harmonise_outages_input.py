from pathlib import Path
from dataclasses import dataclass


@dataclass(frozen=True)
class HarmoniseOutagesInput:
    """Immutable input of the outage harmonisation: the folders with a toplo.bg poll
    log and snapshots, such as the Wayback captures and the live collector. All
    folders are read on every run and their polls merged by time, because the first
    and last sighting of a record can only be rebuilt from the whole sequence."""

    raw_dirs: tuple[Path, ...]
