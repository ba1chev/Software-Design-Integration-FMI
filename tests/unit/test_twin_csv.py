from datetime import UTC, datetime

from app.twin import TwinCsv


def test_csv_opens_in_excel_with_cyrillic_and_iso_dates():
    rows = [
        {"id": "a", "name": "бл. 5, вх. А", "at": datetime(2026, 12, 6, 8, tzinfo=UTC),
         "value": 1.5},
        {"id": "b", "name": None, "value": 2.0}
    ]

    content = TwinCsv().write(rows, ["id", "name", "at", "value"])

    assert content.startswith("﻿id,name,at,value\r\n")
    assert '"бл. 5, вх. А",2026-12-06T08:00:00+00:00,1.5\r\n' in content
    assert content.endswith("b,,,2\r\n")
