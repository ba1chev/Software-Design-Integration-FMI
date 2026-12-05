from dataclasses import dataclass


@dataclass(frozen=True)
class ModelRiskOutput:
    """Result of one run of the risk model: the size of the training panel, the number
    of accidents in the held-out window and the K3 hit rate of the model and of each
    baseline on that window. The run with the same figures is also stored in the
    model_runs table for the dashboard."""

    run_id: int
    cells: int
    train_rows: int
    positives: int
    test_accidents: int
    k3: dict[str, float]
    importance: dict[str, float]
