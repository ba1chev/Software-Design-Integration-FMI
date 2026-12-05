from dataclasses import dataclass


@dataclass(frozen=True)
class CollectArchiveOutput:
    """Result of one backfill run: the captures in the index, the ones fetched in this
    run, the records found in them and the captures that failed or had no records.
    Old captures from before the site embedded its records count as empty, which is
    expected and not an error."""

    captures: int
    fetched: int
    records: int
    empty: int
    failed: int
    error: str | None = None
