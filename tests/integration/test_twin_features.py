import csv
import io
from datetime import UTC, datetime, timedelta

import pandas as pd
from sqlalchemy import text
from fastapi.testclient import TestClient

from app.main import app
from app.harmonise import HarmoniseWriter
from app.routers import export as export_router
from db.db_models import Address, ModelRun, Outage, WeatherHour
from app.twin.twin_builders import build_twin_addresses
from app.plan.plan_builders import build_plan
from app.forecast.forecast_builders import build_forecast
from app.model.model_builders import build_restoration_model
from app.model.model_restoration import ModelRestorationInput
from tests.integration.conftest import square


def test_addresses_are_found_as_people_write_them(session, city):
    writer = HarmoniseWriter(session)
    first = session.execute(text("SELECT geom FROM addresses WHERE id = 1")).scalar_one()
    writer.upsert(Address, [
        {"id": 10, "street": "Ж.К.МЛАДОСТ 3", "number": "351А", "residents": 80,
         "dwellings": 40, "heated_dwellings": 40, "geom": first},
        {"id": 11, "street": "УЛ.МЛАДОСТ", "number": "3", "residents": 5,
         "dwellings": 2, "heated_dwellings": 0, "geom": first},
        {"id": 12, "street": "УЛ.БЕЛАСИЦА", "number": "13", "residents": 5,
         "dwellings": 2, "heated_dwellings": 0, "geom": first}
    ])
    addresses = build_twin_addresses(session)

    block = addresses.search("жк Младост 3, бл. 351")
    street = addresses.search("ул. Младост 3")
    words = addresses.search("беласица")

    assert [a.id for a in block] == [10]
    assert block[0].heated_residents == 80
    # The active accident covers the building.
    assert [o["id"] for o in block[0].outages] == ["active"]
    # The number first, then the estate "Младост 3".
    assert [a.id for a in street] == [11, 10]
    assert [a.id for a in words] == [12]
    assert addresses.search("ул.") == []


def test_restoration_model_feeds_the_predicted_time_of_the_map(session, city):
    now = city
    writer = HarmoniseWriter(session)
    poll = now - timedelta(hours=1)
    # Accidents announced for 10 h that lasted 20 h,
    # restored within one 15-minute poll.
    writer.upsert(Outage, [
        {
            "id": f"old{i}", "kind": "accident",
            "starts_at": now - timedelta(days=10 + i),
            "expected_until": now - timedelta(days=10 + i) + timedelta(hours=10),
            "first_seen_at": now - timedelta(days=10 + i),
            "last_seen_at": now - timedelta(days=10 + i) + timedelta(hours=20),
            "gone_at": now - timedelta(days=10 + i) + timedelta(hours=20, minutes=15),
            "geom": square(23.30, 42.68)
        }
        for i in range(5)
    ] + [{
        # Seen once more much later: no exact end.
        "id": "vague", "kind": "accident", "starts_at": now - timedelta(days=30),
        "expected_until": now - timedelta(days=29), "first_seen_at": now - timedelta(days=30),
        "last_seen_at": now - timedelta(days=29), "gone_at": now - timedelta(days=20),
        "geom": square(23.30, 42.68)
    }])

    output = build_restoration_model(session).run(ModelRestorationInput(now=now))
    row = session.execute(text(
        "SELECT starts_at, expected_until, predicted_until, restored_at "
        "FROM outage_status WHERE id = 'active'"
    )).mappings().one()

    assert output.outages == 5 and output.evaluated == 5 and output.k2 is None
    assert 1 < output.ratios["accident"] < 2 and "repairs" not in output.ratios
    announced = row["expected_until"] - row["starts_at"]
    predicted = row["predicted_until"] - row["starts_at"]
    assert abs(predicted / announced - output.ratios["accident"]) < 0.001
    assert row["restored_at"] is None
    assert poll > row["starts_at"]


def test_forecast_and_repair_windows_read_the_weather(session, city):
    now = city
    hours = pd.date_range(
        pd.Timestamp(now).floor("h") - pd.Timedelta(days=2), periods=24 * 9, freq="h"
    )
    HarmoniseWriter(session).upsert(WeatherHour, [
        {"hour": hour.to_pydatetime(), "temperature_c": -10.0, "is_forecast": hour > now}
        for hour in hours
    ])

    forecast = build_forecast(session).forecast(now)
    windows = build_plan(session).windows(4, "Красно село")

    assert len(forecast.days) == 7
    assert forecast.days[1].temperature_c == -10
    # Two accidents in the last 90 days, +50 % cold.
    assert abs(forecast.days[1].expected - 2 / 90 * 1.5) < 0.01
    assert forecast.last_week == 2
    assert windows and windows[0].degree_hours == 4 * 28
    # The overdue repair in Красно село ended before
    # every window; the published one touches the
    # district and runs from tomorrow on.
    starts, until = now + timedelta(days=1), now + timedelta(days=2)
    for window in windows:
        overlap = window.ends_at > starts and window.starts_at < until
        expected = ["published"] if overlap else []
        assert window.conflicts == expected


def test_outages_export_as_csv(session, city, database):
    app.dependency_overrides[export_router.database.get_session] = database.get_session
    try:
        response = TestClient(app).get(
            "/api/export/outages.csv", params={"state": ["active", "restored"]}
        )
    finally:
        app.dependency_overrides.clear()

    rows = list(csv.DictReader(io.StringIO(response.text.lstrip("﻿"))))
    assert sorted(row["id"] for row in rows) == ["active", "restored"]
    active = next(row for row in rows if row["id"] == "active")
    assert active["heated_residents"] == "50" and active["predicted_until"] == ""
    assert datetime.fromisoformat(active["starts_at"]) < datetime.now(UTC)


def test_model_runs_are_kept_as_history(session, city):
    session.add(ModelRun(model="forecast", trained_at=city, metrics={}, params={}))
    session.commit()

    assert session.execute(text("SELECT count(*) FROM model_runs")).scalar_one() == 1
