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
    """Rebuilds the life of every toplo.bg record from the poll log of the collector.
    Each successful poll points to the snapshot with its content hash, so the records
    of every poll are known even though a snapshot is stored only on change, and a
    poll whose snapshot is missing is counted and skipped."""

    def build(self, raw_dir: Path) -> tuple[list[HarmoniseOutagesSighting], int]:
        snapshots: dict[str, Path] = {}
        first_seen: dict[str, datetime] = {}
        last_seen: dict[str, datetime] = {}
        latest: dict[str, dict[str, Any]] = {}
        records: list[dict[str, Any]] = []
        current = None
        skipped = 0

        for line in (raw_dir / POLLS_FILE).read_text(encoding="utf-8").splitlines():
            poll = json.loads(line)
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
            for record in records:
                key = str(record[ID_FIELD])
                first_seen.setdefault(key, polled_at)
                last_seen[key] = polled_at
                latest[key] = record

        sightings = [
            HarmoniseOutagesSighting(
                record=latest[key], first_seen_at=first_seen[key],
                last_seen_at=last_seen[key]
            )
            for key in latest
        ]
        return sightings, skipped
