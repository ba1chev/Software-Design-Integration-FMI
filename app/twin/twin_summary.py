from datetime import UTC, datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.twin.twin_summary_output import TwinSummaryOutput
from app.twin.twin_config import CURRENT_STATES, HEATLESS_STATES, SUMMARY_QUERY


class TwinSummary:
    """Reads the headline figures of the twin in one query: data freshness, outages by
    state and kind, the people without heating now and the weather for the next day.
    Outages by kind count only those still on the map, and the affected people only
    those in active or overdue outages."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def summary(self) -> TwinSummaryOutput:
        params = {
            "current_states": list(CURRENT_STATES),
            "heatless_states": list(HEATLESS_STATES)
        }
        row = self._session.execute(text(SUMMARY_QUERY), params).mappings().one()

        freshness = None
        if row["last_poll_at"] is not None:
            age = datetime.now(UTC) - row["last_poll_at"]
            freshness = round(age.total_seconds() / 60, 1)

        return TwinSummaryOutput(
            last_poll_at=row["last_poll_at"],
            freshness_minutes=freshness,
            outages_by_state=row["by_state"],
            current_outages_by_kind=row["by_kind"],
            affected_buildings=row["affected_buildings"],
            affected_residents=row["affected_residents"],
            affected_heated_residents=row["affected_heated_residents"],
            temperature_now_c=row["temperature_now_c"],
            temperature_min_24h_c=row["temperature_min_24h_c"]
        )
