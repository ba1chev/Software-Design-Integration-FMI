from sqlalchemy.orm import Session

from app.twin import TwinSummary


def build_twin_summary(session: Session) -> TwinSummary:
    return TwinSummary(session)
