from pathlib import Path
from dataclasses import dataclass


@dataclass(frozen=True)
class HarmoniseFileInput:
    """Immutable input of a harmonisation step that reads one raw file, such as a
    Sofiaplan GeoJSON dataset or an Open-Meteo response. The file is the one saved by
    the matching collector, so the step depends only on the disk and can be repeated
    without asking the source again."""

    path: Path
