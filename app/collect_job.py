import sys

from app.paths import TOPLO_RAW_DIR
from app.collect.collect_toplo import CollectToploInput
from app.collect.collect_toplo.collect_toplo_config import TOPLO_URL
from app.collect.collect_builders import build_toplo_client, build_toplo_collect


def main() -> int:
    input = CollectToploInput(url=TOPLO_URL, raw_dir=TOPLO_RAW_DIR)
    with build_toplo_client() as client:
        output = build_toplo_collect(client).collect(input)

    if output.error:
        print(f"{output.polled_at.isoformat()} error: {output.error}", file=sys.stderr)
        return 1

    state = f"changed -> {output.snapshot.name}" if output.changed else "unchanged"
    print(f"{output.polled_at.isoformat()} {output.records} records, {state}")
    return 0


# Run by launchd every 15 minutes, see
# scripts/launchd in the repository.
if __name__ == "__main__":
    sys.exit(main())
