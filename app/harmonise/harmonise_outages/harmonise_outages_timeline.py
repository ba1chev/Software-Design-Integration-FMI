import json
from typing import Any
from pathlib import Path
from datetime import datetime

from app.collect.collect_toplo.collect_toplo_config import ID_FIELD
from app.harmonise.harmonise_outages.harmonise_outages_config import POLLS_FILE
from app.harmonise.harmonise_outages.harmonise_outages_sighting import (
    HarmoniseOutagesSighting
)


class HarmoniseOutagesTimeline:
    """Rebuilds the life of every toplo.bg record from the poll logs of the collectors.
    Polls of all folders are merged by time, and each successful poll points to the
    snapshot with its content hash, so the records of every poll are known although a
    snapshot is stored only on change; a poll whose snapshot is missing is skipped."""

    def build(self,
            raw_dirs: tuple[Path, ...]) -> tuple[list[HarmoniseOutagesSighting], int]:
        snapshots: dict[str, Path] = {}
        first_seen: dict[str, datetime] = {}
        last_seen: dict[str, datetime] = {}
        latest: dict[str, dict[str, Any]] = {}
        gone: dict[str, datetime] = {}
        records: list[dict[str, Any]] = []
        current = None
        skipped = 0

        for raw_dir, poll in self._polls(raw_dirs):
            digest = poll.get("sha256")
            # Failed polls have no hash and say
            # nothing about the published records.
            if not digest:
                continue
            if poll.get("snapshot"):
                snapshots[digest] = raw_dir / poll["snapshot"]
            if digest != current:
                path = snapshots.get(digest)
                if path is None or not path.exists():
                    skipped += 1
                    continue
                records = json.loads(path.read_text(encoding="utf-8"))
                current = digest

            polled_at = datetime.fromisoformat(poll["polled_at"])
            keys = set()
            for record in records:
                key = str(record[ID_FIELD])
                first_seen.setdefault(key, polled_at)
                last_seen[key] = polled_at
                latest[key] = record
                keys.add(key)
            # A record that comes back was not restored;
            # the first poll without it is kept only once.
            for key in latest.keys() - keys:
                gone.setdefault(key, polled_at)
            for key in keys:
                gone.pop(key, None)

        sightings = [
            HarmoniseOutagesSighting(
                record=latest[key], first_seen_at=first_seen[key],
                last_seen_at=last_seen[key], gone_at=gone.get(key)
            )
            for key in latest
        ]
        return sightings, skipped

    def _polls(self, raw_dirs: tuple[Path, ...]) -> list[tuple[Path, dict[str, Any]]]:
        polls = []
        for raw_dir in raw_dirs:
            # A collector that never ran has no log yet.
            log = raw_dir / POLLS_FILE
            if not log.exists():
                continue
            for line in log.read_text(encoding="utf-8").splitlines():
                polls.append((raw_dir, json.loads(line)))

        return sorted(polls, key=lambda item: item[1]["polled_at"])
