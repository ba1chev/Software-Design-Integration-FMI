import json
from datetime import timedelta

from sqlalchemy import text

from app.twin import TwinState
from app.harmonise import HarmoniseWriter
from db.db_models import Outage
from tests.integration.conftest import square
from app.twin.twin_builders import build_twin_layers, build_twin_summary


def test_outage_states_follow_the_last_poll_and_the_dates(session, city):
    rows = session.execute(text(
        "SELECT id, state, buildings, residents, heated_residents FROM outage_status"
    )).mappings().all()

    by_id = {row["id"]: row for row in rows}
    assert {key: row["state"] for key, row in by_id.items()} == {
        "active": "active", "overdue": "overdue", "published": "published",
        "restored": "restored"
    }
    # 100 residents, half of the dwellings heated;
    # a missing heated count means none.
    assert dict(by_id["active"]) | {"id": None, "state": None} == {
        "id": None, "state": None, "buildings": 1, "residents": 100,
        "heated_residents": 50
    }
    assert by_id["overdue"]["residents"] == 50 and by_id["overdue"]["heated_residents"] == 0


def test_writer_upserts_without_duplicates(session, city):
    writer = HarmoniseWriter(session)
    row = session.execute(text(
        "SELECT * FROM outages WHERE id = 'active'"
    )).mappings().one()

    renamed = dict(row) | {"name": "бл. 5"}
    written = writer.upsert(Outage, [dict(row), renamed])

    assert written == 1
    assert session.execute(text("SELECT count(*) FROM outages")).scalar_one() == 4
    assert session.execute(text(
        "SELECT name FROM outages WHERE id = 'active'"
    )).scalar_one() == "бл. 5"


def test_layers_show_the_current_outages_and_the_districts(session, city):
    layers = build_twin_layers(session)

    current = json.loads(layers.outages(
        [TwinState.PUBLISHED, TwinState.ACTIVE, TwinState.OVERDUE]
    ))
    history = json.loads(layers.outages([TwinState.RESTORED]))
    districts = json.loads(layers.districts())

    assert sorted(f["id"] for f in current["features"]) == [
        "active", "overdue", "published"
    ]
    assert [f["id"] for f in history["features"]] == ["restored"]
    assert current["features"][0]["geometry"]["type"] == "MultiPolygon"
    props = {f["id"]: f["properties"] for f in districts["features"]}
    assert props["01"]["affected_residents"] == 50
    assert props["02"]["affected_buildings"] == 1
    assert json.loads(layers.network())["features"] == []


def test_summary_counts_the_people_without_heating_now(session, city):
    summary = build_twin_summary(session).summary()

    assert summary.outages_by_state == {
        "active": 1, "overdue": 1, "published": 1, "restored": 1
    }
    assert summary.current_outages_by_kind == {"accident": 1, "repairs": 2}
    assert summary.affected_buildings == 2
    assert summary.affected_residents == 150
    assert summary.affected_heated_residents == 50
    assert 55 <= summary.freshness_minutes <= 65
    assert summary.temperature_now_c is None


def test_layers_of_an_empty_twin_are_empty_collections(session):
    # Right after a fresh install, before the first
    # harmonisation, the map must still load.
    layers = build_twin_layers(session)

    for layer in (layers.districts(), layers.network(), layers.risk(),
            layers.outages([TwinState.ACTIVE]), layers.timeline(7)):
        assert json.loads(layer)["features"] == []


def test_timeline_replays_the_outages_of_the_last_days(session, city):
    # An accident restored three weeks ago is
    # outside the default week.
    HarmoniseWriter(session).upsert(Outage, [{
        "id": "old", "kind": "accident", "starts_at": city - timedelta(days=22),
        "expected_until": city - timedelta(days=21),
        "first_seen_at": city - timedelta(days=22),
        "last_seen_at": city - timedelta(days=21), "geom": square(23.30, 42.68)
    }])
    layers = build_twin_layers(session)

    week = json.loads(layers.timeline(7))
    spans = {feature["id"]: feature["properties"] for feature in week["features"]}
    # Published outages have not started, and the
    # current ones last until the last poll.
    assert set(spans) == {"active", "overdue", "restored"}
    assert spans["active"]["ends_at"] is None
    assert spans["restored"]["ends_at"] is not None
    assert week["to"] is not None
    assert "old" in {feature["id"] for feature in json.loads(layers.timeline(30))["features"]}
