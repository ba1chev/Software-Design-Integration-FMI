from typing import Any
from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class HarmoniseOutagesSighting:
    """One toplo.bg record as seen across all polls: its latest published version and
    the first and last poll that contained it. The last sighting is when the heating
    was most likely restored, because the site removes a record as soon as the
    operator closes it; the first poll without it bounds that moment from above."""

    record: dict[str, Any]
    first_seen_at: datetime
    last_seen_at: datetime
    # First successful poll without the record;
    # None while it is still on the map.
    gone_at: datetime | None = None
