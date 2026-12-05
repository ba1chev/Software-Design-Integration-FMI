from dataclasses import dataclass


@dataclass(frozen=True)
class HarmoniseOutput:
    """Result of one harmonisation step: the number of rows written to the database and
    the number of source items that were skipped. A skipped item is one the twin cannot
    use, for example a feature without a valid geometry or a boundary line in the
    network dataset, and it is counted rather than failing the step."""

    rows: int
    skipped: int
