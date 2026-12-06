import sys
from datetime import UTC, datetime

from app.paths import MODELS_DIR
from db.db_builders import build_database
from app.model.model_risk import ModelRiskInput
from app.model.model_restoration import ModelRestorationInput
from app.forecast.forecast_builders import build_forecast
from app.model.model_builders import build_restoration_model, build_risk_model


def main() -> int:
    database = build_database()
    database.init()

    now = datetime.now(UTC)
    with database.create_session() as session:
        input = ModelRiskInput(now=now, model_dir=MODELS_DIR)
        output = build_risk_model(session).run(input)
        restoration = build_restoration_model(session).run(
            ModelRestorationInput(now=now)
        )
        forecast = build_forecast(session).evaluate(now)

    print(
        f"risk: {output.cells} cells, {output.train_rows} panel rows, "
        f"{output.positives} positives, run {output.run_id}"
    )
    print(f"K3 on {output.test_accidents} held-out accidents (target >= 0.5):")
    for name, rate in output.k3.items():
        print(f"  {name:<10} {rate:.1%}")
    top = sorted(output.importance.items(), key=lambda item: -item[1])[:5]
    print("importance: " + ", ".join(f"{name} {gain:.0%}" for name, gain in top))

    print(
        f"restoration: {restoration.outages} restored outages with a known end, "
        f"{restoration.evaluated} evaluated, run {restoration.run_id}"
    )
    if restoration.ratios:
        print("  ratios: " + ", ".join(f"{k} {v:g}" for k, v in restoration.ratios.items()))
    if restoration.mae_model is not None:
        print(
            f"  MAE model {restoration.mae_model} h, announced "
            f"{restoration.mae_announced} h, K2 {restoration.k2} (target >= 0.2)"
        )
    print(f"forecast: K4 backtest on {forecast.origins} days, run {forecast.run_id}")
    if forecast.mae_model is not None:
        print(
            f"  MAE model {forecast.mae_model}, naive {forecast.mae_naive}, "
            f"K4 {forecast.k4} (target >= 0.2)"
        )
    return 0


# Retrains the models (risk, restoration, accident
# forecast) and rescores the cells; run after new
# data has been harmonised.
if __name__ == "__main__":
    sys.exit(main())
