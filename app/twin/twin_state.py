from enum import StrEnum


class TwinState(StrEnum):
    """Life-cycle state of an outage in the twin, derived in the outage_status view
    from the dates of the record and the last poll that saw it. Published outages
    have not started yet, active ones are within their announced window, overdue ones
    are past it and restored ones are no longer on the map."""

    PUBLISHED = "published"
    ACTIVE = "active"
    OVERDUE = "overdue"
    RESTORED = "restored"
