from pathlib import Path
from dataclasses import dataclass


@dataclass(frozen=True)
class CollectSofiaplanInput:
    """Immutable options for downloading one Sofiaplan dataset: its numeric id, the
    folder of the raw files, the HTTP timeout in seconds and whether to download it
    again. The datasets are static, so an existing file is reused unless refresh is
    set, which keeps the API from being hit on every run."""

    dataset_id: int
    raw_dir: Path
    timeout: float = 180.0
    refresh: bool = False
