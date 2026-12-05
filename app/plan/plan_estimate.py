from dataclasses import dataclass


@dataclass(frozen=True)
class PlanEstimate:
    """Simulated quantity given as its mean and the band of the 10th to the 90th
    percentile over the Monte Carlo runs. The band shows how much the outcome varies
    by chance alone, so a scenario is judged by more than a single number."""

    mean: float
    low: float
    high: float
