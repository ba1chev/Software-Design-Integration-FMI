from pathlib import Path
from dataclasses import dataclass


@dataclass(frozen=True)
class CollectSofiaplanOutput:
    """Result of downloading one Sofiaplan dataset: the path of the GeoJSON file, the
    number of features in it and whether it was downloaded in this call or reused
    from an earlier run. On failure the path is None and error holds the reason, so
    the caller can skip the harmonisation of that dataset."""

    path: Path | None
    features: int
    downloaded: bool
    error: str | None = None
