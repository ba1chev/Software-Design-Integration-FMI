from typing import Any
from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class TwinModelRun:
    """Latest training run of one model of the twin with its evaluation. The metrics
    are stored as the model wrote them, for example the K3 hit rates of the risk
    model and of its baselines on the held-out window, so the dashboard shows the
    figures without recomputing anything."""

    model: str
    trained_at: datetime
    metrics: dict[str, Any]
