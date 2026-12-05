from dataclasses import dataclass


@dataclass(frozen=True)
class PlanBacktestOutput:
    """Result of the K1 backtest: the replacement pieces built, the accidents of the
    held-out window with their resident-hours and, per budget, the share of those
    resident-hours the recommendation and the age baseline would have avoided. The
    same figures are stored in the model_runs table."""

    run_id: int
    pieces: int
    test_accidents: int
    test_k1: float
    budgets: dict[str, dict[str, float | None]]
