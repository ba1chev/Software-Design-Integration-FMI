import json
import hashlib
from typing import Any
from pathlib import Path
from datetime import datetime


class CollectToploStore:
    """Keeps the raw data of the toplo.bg collector in one folder. Every poll appends a
    line to polls.jsonl, and a snapshot of the records is written only when their hash
    differs from the last one, because the site keeps no history and the snapshots are
    the only record of past breakdowns."""

    def __init__(self, raw_dir: Path) -> None:
        self._raw_dir = raw_dir
        self._log = raw_dir / "polls.jsonl"
        self._last_hash = raw_dir / "last_hash.txt"

    def save(self, polled_at: datetime, records: list[dict[str, Any]]) -> Path | None:
        payload = json.dumps(records, ensure_ascii=False, sort_keys=True)
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        snapshot = None

        if digest != self._read_last_hash():
            snapshot = self._snapshot_path(polled_at)
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            snapshot.write_text(payload, encoding="utf-8")
            self._last_hash.write_text(digest, encoding="utf-8")

        name = str(snapshot.relative_to(self._raw_dir)) if snapshot else None
        entry = {"records": len(records), "sha256": digest, "snapshot": name}
        self.log(polled_at, entry)
        return snapshot

    def log(self, polled_at: datetime, fields: dict[str, Any]) -> None:
        self._raw_dir.mkdir(parents=True, exist_ok=True)
        line = {"polled_at": polled_at.isoformat(), **fields}
        with self._log.open("a", encoding="utf-8") as log:
            log.write(json.dumps(line, ensure_ascii=False) + "\n")

    def _read_last_hash(self) -> str | None:
        if not self._last_hash.exists():
            return None

        return self._last_hash.read_text(encoding="utf-8").strip()

    def _snapshot_path(self, polled_at: datetime) -> Path:
        day = polled_at.strftime("%Y-%m-%d")
        return self._raw_dir / "snapshots" / day / polled_at.strftime("%H%M%SZ.json")
