from dataclasses import dataclass


@dataclass(frozen=True)
class ModelRestorationOutput:
    """Result of one run of the restoration model: the ratio of the actual to the
    announced duration of every kind with data, the number of restored outages it rests on and
    the K2 comparison of the mean absolute errors of the model and of the announced
    time. K2 stays empty until enough outages have been evaluated."""

    run_id: int
    outages: int
    evaluated: int
    ratios: dict[str, float]
    mae_model: float | None
    mae_announced: float | None
    # 1 - mae_model / mae_announced (target >= 0.2).
    k2: float | None
