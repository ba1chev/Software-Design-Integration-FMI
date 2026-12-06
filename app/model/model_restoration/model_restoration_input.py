from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class ModelRestorationInput:
    """Immutable options for one run of the restoration model: the moment it is run
    for. Every evaluated outage is predicted only from the outages restored before it
    started, so the evaluation needs no separate cutoff and grows with the live
    history of the collector."""

    now: datetime
