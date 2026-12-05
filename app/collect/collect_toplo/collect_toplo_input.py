from pathlib import Path
from dataclasses import dataclass


@dataclass(frozen=True)
class CollectToploInput:
    """Immutable options for one poll of the toplo.bg map: the page to read, the folder
    of the raw data and the HTTP timeout in seconds. The folder holds the log of all
    polls and one snapshot for every change of the published records, so it grows only
    when the map changes."""

    url: str
    raw_dir: Path
    timeout: float = 30.0
