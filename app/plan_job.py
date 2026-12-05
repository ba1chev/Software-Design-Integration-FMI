import sys
from datetime import UTC, datetime

from db.db_builders import build_database
from app.plan import PlanBacktestInput
from app.plan.plan_builders import build_plan_backtest


def main() -> int:
    database = build_database()
    database.init()

    with database.create_session() as session:
        input = PlanBacktestInput(now=datetime.now(UTC))
        output = build_plan_backtest(session).run(input)

    print(f"plan: {output.pieces} pieces, run {output.run_id}")
    print(
        f"K1 backtest on {output.test_accidents} held-out accidents, "
        f"{output.test_k1:,} resident-hours (share avoided):"
    )
    for budget, result in output.budgets.items():
        print(
            f"  {budget:>3} km  recommended {result['recommended']:.1%}  "
            f"age {result['age']:.1%}  history {result['history']:.1%}"
        )
    return 0


# Cuts the network into pieces and backtests the
# recommendations; run after app.model_job.
if __name__ == "__main__":
    sys.exit(main())
