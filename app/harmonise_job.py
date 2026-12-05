import sys
import argparse
from pathlib import Path
from collections.abc import Callable

from db.db_builders import build_database
from app.collect.collect_meteo import CollectMeteoInput
from app.collect.collect_archive import CollectArchiveInput
from app.harmonise import HarmoniseFileInput, HarmoniseOutput
from app.collect.collect_sofiaplan import CollectSofiaplanInput
from app.harmonise.harmonise_outages import HarmoniseOutagesInput
from app.collect.collect_toplo.collect_toplo_config import TOPLO_URL
from app.paths import (
    METEO_RAW_DIR, SOFIAPLAN_RAW_DIR, TOPLO_ARCHIVE_RAW_DIR, TOPLO_RAW_DIRS
)
from app.collect.collect_builders import (
    build_archive_collect, build_http_client, build_meteo_collect,
    build_sofiaplan_collect
)
from app.collect.collect_sofiaplan.collect_sofiaplan_config import (
    ADDRESSES_DATASET, DISTRICTS_DATASET, NETWORK_DATASET
)
from app.harmonise.harmonise_builders import (
    build_addresses_harmonise, build_districts_harmonise, build_network_harmonise,
    build_outages_harmonise, build_weather_harmonise
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Load all sources into PostGIS.")
    parser.add_argument(
        "--refresh", action="store_true", help="download the static datasets again"
    )
    args = parser.parse_args()

    database = build_database()
    database.init()
    paths, errors = _collect(args.refresh)

    with database.create_session() as session:
        steps: list[tuple[str, Callable[[], HarmoniseOutput] | None]] = [
            ("districts", _file_step(
                build_districts_harmonise(session), paths.get(DISTRICTS_DATASET)
            )),
            ("network", _file_step(
                build_network_harmonise(session), paths.get(NETWORK_DATASET)
            )),
            ("addresses", _file_step(
                build_addresses_harmonise(session), paths.get(ADDRESSES_DATASET)
            )),
            ("weather", _file_step(
                build_weather_harmonise(session), paths.get("meteo")
            )),
            ("outages", lambda: build_outages_harmonise(session).harmonise(
                HarmoniseOutagesInput(raw_dirs=TOPLO_RAW_DIRS)
            ))
        ]
        for name, step in steps:
            errors += _run(session, name, step)

    return 1 if errors else 0


def _collect(refresh: bool) -> tuple[dict[int | str, Path], int]:
    paths: dict[int | str, Path] = {}
    errors = 0
    with build_http_client() as client:
        sofiaplan = build_sofiaplan_collect(client)
        for dataset_id in (DISTRICTS_DATASET, NETWORK_DATASET, ADDRESSES_DATASET):
            output = sofiaplan.collect(CollectSofiaplanInput(
                dataset_id=dataset_id, raw_dir=SOFIAPLAN_RAW_DIR, refresh=refresh
            ))
            if output.path is None:
                print(f"sofiaplan {dataset_id}: error: {output.error}", file=sys.stderr)
                errors += 1
                continue
            state = "downloaded" if output.downloaded else "cached"
            print(f"sofiaplan {dataset_id}: {output.features} features, {state}")
            paths[dataset_id] = output.path

        input = CollectMeteoInput(raw_dir=METEO_RAW_DIR)
        meteo = build_meteo_collect(client).collect(input)
        if meteo.path is None:
            print(f"meteo: error: {meteo.error}", file=sys.stderr)
            errors += 1
        else:
            print(f"meteo: {meteo.hours} hours")
            paths["meteo"] = meteo.path

        input = CollectArchiveInput(url=TOPLO_URL, raw_dir=TOPLO_ARCHIVE_RAW_DIR)
        archive = build_archive_collect(client).collect(input)
        if archive.error:
            print(f"archive: error: {archive.error}", file=sys.stderr)
            errors += 1
        else:
            print(
                f"archive: {archive.captures} captures, {archive.fetched} fetched, "
                f"{archive.records} records, {archive.empty} empty, "
                f"{archive.failed} failed"
            )

    return paths, errors


def _file_step(harmonise, path: Path | None) -> Callable[[], HarmoniseOutput] | None:
    # A source that failed to download has
    # no file, so its step is skipped.
    if path is None:
        return None

    return lambda: harmonise.harmonise(HarmoniseFileInput(path=path))


def _run(session, name: str, step: Callable[[], HarmoniseOutput] | None) -> int:
    if step is None:
        print(f"{name}: skipped, source missing", file=sys.stderr)
        return 1

    # A failing step must not stop the others,
    # so its transaction is rolled back.
    try:
        output = step()
    except Exception as e:
        session.rollback()
        print(f"{name}: error: {e}", file=sys.stderr)
        return 1

    print(f"{name}: {output.rows} rows, {output.skipped} skipped")
    return 0


# Loads every source into PostGIS; the
# database must be up (docker compose up -d).
if __name__ == "__main__":
    sys.exit(main())
