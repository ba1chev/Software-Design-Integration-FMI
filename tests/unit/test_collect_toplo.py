import json

import httpx

from app.collect.collect_toplo import CollectToplo, CollectToploInput
from app.collect.collect_toplo.collect_toplo_parser import CollectToploParser

PAGE = (
    '<script>var info = {"ContentItemId": "b2", "AccidentId": 7, "Name": "Младост"};'
    '</script><script>var info = {"ContentItemId": "a1", "AccidentId": 9, "Type": 0};'
    '</script><script>var info = {"Name": "no id"};</script>'
    '<script>var info = {broken</script>'
)


def test_parser_keeps_records_with_an_id_sorted_without_volatile_fields():
    records = CollectToploParser().parse(PAGE)

    assert [record["ContentItemId"] for record in records] == ["a1", "b2"]
    assert all("AccidentId" not in record for record in records)


def test_parser_returns_nothing_for_a_page_without_records():
    assert CollectToploParser().parse("<html>maintenance</html>") == []


def collector(pages: list[httpx.Response]) -> CollectToplo:
    # Answers the polls in order, like the site
    # would between two runs.
    responses = iter(pages)
    transport = httpx.MockTransport(lambda request: next(responses))
    return CollectToplo(httpx.Client(transport=transport), CollectToploParser())


def polls(raw_dir) -> list[dict]:
    lines = (raw_dir / "polls.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def test_a_snapshot_is_written_only_when_the_records_change(tmp_path):
    input = CollectToploInput(url="https://toplo.test/map", raw_dir=tmp_path)
    toplo = collector([httpx.Response(200, text=PAGE)] * 2)

    first = toplo.collect(input)
    second = toplo.collect(input)

    assert first.changed and first.records == 2 and first.snapshot.exists()
    assert not second.changed and second.snapshot is None
    log = polls(tmp_path)
    assert len(log) == 2 and log[0]["sha256"] == log[1]["sha256"]
    assert log[0]["snapshot"] and log[1]["snapshot"] is None


def test_an_empty_page_is_an_error_not_a_city_without_outages(tmp_path):
    input = CollectToploInput(url="https://toplo.test/map", raw_dir=tmp_path)

    output = collector([httpx.Response(200, text="<html></html>")]).collect(input)

    assert output.error == "no records found in the page" and output.records == 0
    assert "sha256" not in polls(tmp_path)[0]


def test_a_failed_request_is_logged_and_stores_nothing(tmp_path):
    input = CollectToploInput(url="https://toplo.test/map", raw_dir=tmp_path)

    output = collector([httpx.Response(503)]).collect(input)

    assert output.error and not output.changed
    assert not (tmp_path / "snapshots").exists()
    assert "error" in polls(tmp_path)[0]
