import sys
from datetime import UTC, datetime

from app.paths import MODELS_DIR
from db.db_builders import build_database
from app.model.model_risk import ModelRiskInput
from app.model.model_builders import build_risk_model


def main() -> int:
    database = build_database()
    database.init()

    with database.create_session() as session:
        input = ModelRiskInput(now=datetime.now(UTC), model_dir=MODELS_DIR)
        output = build_risk_model(session).run(input)

    print(
        f"risk: {output.cells} cells, {output.train_rows} panel rows, "
        f"{output.positives} positives, run {output.run_id}"
    )
    print(f"K3 on {output.test_accidents} held-out accidents (target >= 0.5):")
    for name, rate in output.k3.items():
        print(f"  {name:<10} {rate:.1%}")
    top = sorted(output.importance.items(), key=lambda item: -item[1])[:5]
    print("importance: " + ", ".join(f"{name} {gain:.0%}" for name, gain in top))
    return 0


# Retrains the models and rescores the cells;
# run after new data has been harmonised.
if __name__ == "__main__":
    sys.exit(main())
