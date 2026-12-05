import json
import time
from datetime import UTC, datetime

import httpx

from app.collect import CollectBase
from app.collect.collect_toplo import CollectToploParser, CollectToploStore
from app.collect.collect_archive.collect_archive_input import CollectArchiveInput
from app.collect.collect_archive.collect_archive_output import CollectArchiveOutput
from app.collect.collect_archive.collect_archive_config import (
    CAPTURE_URL, CDX_URL, TIMESTAMP_FORMAT
)


class CollectArchive(CollectBase[
    CollectArchiveInput, CollectArchiveOutput
]):
    """Collector of the past states of the toplo.bg map from the Wayback Machine. Each
    capture is parsed like a live poll and stored with the capture time in the same
    layout as the live collector, so the outage harmonisation reads both folders
    alike; captures are fetched oldest first and only once."""

    def __init__(self, client: httpx.Client, parser: CollectToploParser) -> None:
        self._client = client
        self._parser = parser

    def collect(self, input: CollectArchiveInput) -> CollectArchiveOutput:
        try:
            timestamps = self._timestamps(input)
        except Exception as e:
            return CollectArchiveOutput(
                captures=0, fetched=0, records=0, empty=0, failed=0, error=str(e)
            )

        store = CollectToploStore(input.raw_dir)
        last = self._last_stored(input)
        new = [t for t in timestamps if last is None or self._time(t) > last]
        records = empty = failed = 0

        for index, timestamp in enumerate(new):
            if index:
                time.sleep(input.delay)
            url = CAPTURE_URL.format(timestamp=timestamp, url=input.url)
            try:
                response = self._client.get(url, timeout=input.timeout)
                response.raise_for_status()
                parsed = self._parser.parse(response.text)
            except Exception:
                failed += 1
                continue

            # Captures from before the site embedded its
            # records hold none and are not stored.
            if not parsed:
                empty += 1
                continue
            store.save(self._time(timestamp), parsed)
            records += len(parsed)

        return CollectArchiveOutput(
            captures=len(timestamps), fetched=len(new), records=records, empty=empty,
            failed=failed
        )

    def _timestamps(self, input: CollectArchiveInput) -> list[str]:
        params = {
            "url": input.url,
            "output": "json",
            "fl": "timestamp",
            "filter": "statuscode:200",
            "collapse": "digest"
        }
        response = self._client.get(CDX_URL, params=params, timeout=input.timeout)
        response.raise_for_status()
        # The first row of the index is the header.
        rows = response.json()[1:]
        return sorted({row[0] for row in rows})

    def _last_stored(self, input: CollectArchiveInput) -> datetime | None:
        polls = input.raw_dir / "polls.jsonl"
        if not polls.exists():
            return None

        lines = polls.read_text(encoding="utf-8").splitlines()
        times = [json.loads(line)["polled_at"] for line in lines]
        return max(map(datetime.fromisoformat, times))

    def _time(self, timestamp: str) -> datetime:
        return datetime.strptime(timestamp, TIMESTAMP_FORMAT).replace(tzinfo=UTC)
