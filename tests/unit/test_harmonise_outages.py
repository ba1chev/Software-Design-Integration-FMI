import json
from pathlib import Path
from datetime import datetime

from app.harmonise import HarmoniseGeoJSONReader, HarmoniseGeometry
from app.harmonise.harmonise_outages import HarmoniseOutages, HarmoniseOutagesInput
from app.harmonise.harmonise_outages import HarmoniseOutagesTimeline

ZONE = json.dumps([{"type": "Feature", "geometry": {
    "type": "Polygon",
    "coordinates": [[[23.3, 42.6], [23.31, 42.6], [23.31, 42.61], [23.3, 42.6]]]
}}])


def write_polls(raw_dir: Path, polls: list[dict], snapshots: dict[str, list]) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name, records in snapshots.items():
        path = raw_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(records), encoding="utf-8")
    lines = [json.dumps(poll) for poll in polls]
    (raw_dir / "polls.jsonl").write_text("\n".join(lines), encoding="utf-8")


def at(hour: int) -> str:
    return f"2026-12-05T{hour:02d}:00:00+00:00"


def test_timeline_rebuilds_the_first_and_last_sighting_of_every_record(tmp_path):
    a, b = {"ContentItemId": "a"}, {"ContentItemId": "b"}
    write_polls(tmp_path, [
        {"polled_at": at(1), "sha256": "h1", "snapshot": "s/1.json"},
        # Unchanged: the poll points to no new file.
        {"polled_at": at(2), "sha256": "h1", "snapshot": None},
        # A failed poll says nothing about the map.
        {"polled_at": at(3), "error": "timeout"},
        {"polled_at": at(4), "sha256": "h2", "snapshot": "s/2.json"}
    ], {"s/1.json": [a, b], "s/2.json": [b]})

    sightings, skipped = HarmoniseOutagesTimeline().build((tmp_path,))

    seen = {s.record["ContentItemId"]: s for s in sightings}
    assert skipped == 0
    assert seen["a"].first_seen_at.hour == 1 and seen["a"].last_seen_at.hour == 2
    assert seen["b"].first_seen_at.hour == 1 and seen["b"].last_seen_at.hour == 4


def test_timeline_merges_folders_by_time_and_skips_missing_snapshots(tmp_path):
    archive, live = tmp_path / "archive", tmp_path / "live"
    write_polls(archive, [
        {"polled_at": at(1), "sha256": "h1", "snapshot": "s/1.json"}
    ], {"s/1.json": [{"ContentItemId": "a"}]})
    write_polls(live, [
        {"polled_at": at(5), "sha256": "h2", "snapshot": "s/gone.json"},
        {"polled_at": at(6), "sha256": "h1", "snapshot": None}
    ], {})

    sightings, skipped = HarmoniseOutagesTimeline().build((live, archive))

    assert skipped == 1
    assert sightings[0].first_seen_at.hour == 1 and sightings[0].last_seen_at.hour == 6


class FakeWriter:
    def __init__(self) -> None:
        self.rows: list[dict] = []

    def upsert(self, model, rows: list[dict]) -> int:
        self.rows = rows
        return len(rows)


def test_records_become_outage_rows_with_kinds_dates_and_zones(tmp_path):
    repair = {
        "ContentItemId": "r1", "Type": "1", "Status": 2, "Locally": "True",
        "FromDate": "2026-12-05T08:00:00+02:00", "UntilDate": "2026-12-06T18:00:00+02:00",
        "GeolocationSerialized": ZONE
    }
    unknown = {"ContentItemId": "u1", "Type": 9, "GeolocationSerialized": None}
    write_polls(tmp_path, [
        {"polled_at": at(1), "sha256": "h1", "snapshot": "s/1.json"}
    ], {"s/1.json": [repair, unknown]})
    writer = FakeWriter()
    outages = HarmoniseOutages(
        HarmoniseGeoJSONReader(), HarmoniseGeometry(), HarmoniseOutagesTimeline(), writer
    )

    output = outages.harmonise(HarmoniseOutagesInput(raw_dirs=(tmp_path,)))

    rows = {row["id"]: row for row in writer.rows}
    assert output.rows == 2
    assert rows["r1"]["kind"] == "repairs" and rows["r1"]["locally"] is True
    assert rows["r1"]["starts_at"] == datetime.fromisoformat("2026-12-05T06:00:00+00:00")
    assert rows["r1"]["geom"] is not None
    assert rows["u1"]["kind"] == "unknown" and rows["u1"]["geom"] is None


def test_timeline_keeps_the_first_poll_without_a_record(tmp_path):
    a, b = {"ContentItemId": "a"}, {"ContentItemId": "b"}
    write_polls(tmp_path, [
        {"polled_at": at(1), "sha256": "h1", "snapshot": "s/1.json"},
        {"polled_at": at(2), "sha256": "h2", "snapshot": "s/2.json"},
        {"polled_at": at(3), "sha256": "h2", "snapshot": None},
        # b comes back: it was not restored at 02:00.
        {"polled_at": at(4), "sha256": "h1", "snapshot": None},
        {"polled_at": at(5), "sha256": "h3", "snapshot": "s/3.json"}
    ], {"s/1.json": [a, b], "s/2.json": [a], "s/3.json": [b]})

    sightings, _ = HarmoniseOutagesTimeline().build((tmp_path,))

    seen = {s.record["ContentItemId"]: s for s in sightings}
    assert seen["a"].gone_at.hour == 5
    assert seen["b"].gone_at is None
