from dataclasses import dataclass


@dataclass(frozen=True)
class ForecastEvaluation:
    """Result of the K4 backtest: one forecast for every day of the held-out window,
    made with the data before it, and the mean absolute error of its seven-day total
    next to that of the naive forecast. The run with the same figures is also stored
    in the model_runs table for the dashboard."""

    run_id: int
    origins: int
    mae_model: float | None
    mae_naive: float | None
    # 1 - mae_model / mae_naive (target >= 0.2).
    k4: float | None
