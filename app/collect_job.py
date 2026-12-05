import sys

from db.db_builders import build_database
from app.paths import TOPLO_RAW_DIR, TOPLO_RAW_DIRS
from app.collect.collect_toplo import CollectToploInput
from app.harmonise.harmonise_outages import HarmoniseOutagesInput
from app.collect.collect_toplo.collect_toplo_config import TOPLO_URL
from app.harmonise.harmonise_builders import build_outages_harmonise
from app.collect.collect_builders import build_http_client, build_toplo_collect


def main() -> int:
    input = CollectToploInput(url=TOPLO_URL, raw_dir=TOPLO_RAW_DIR)
    with build_http_client() as client:
        output = build_toplo_collect(client).collect(input)

    if output.error:
        print(f"{output.polled_at.isoformat()} error: {output.error}", file=sys.stderr)
        return 1

    state = f"changed -> {output.snapshot.name}" if output.changed else "unchanged"
    print(f"{output.polled_at.isoformat()} {output.records} records, {state}")
    _harmonise_outages()
    return 0


def _harmonise_outages() -> None:
    # Every poll moves the last sighting forward,
    # so the outages are loaded even when nothing
    # changed. A stopped database only delays
    # them: the raw data is already saved.
    try:
        with build_database().create_session() as session:
            harmonise = build_outages_harmonise(session)
            output = harmonise.harmonise(HarmoniseOutagesInput(raw_dirs=TOPLO_RAW_DIRS))
    except Exception as e:
        print(f"outages not loaded: {e}", file=sys.stderr)
        return

    print(f"outages: {output.rows} rows")


# Run by launchd every 15 minutes, see
# scripts/launchd in the repository.
if __name__ == "__main__":
    sys.exit(main())
