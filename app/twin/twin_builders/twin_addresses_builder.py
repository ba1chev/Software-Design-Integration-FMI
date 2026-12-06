from sqlalchemy.orm import Session

from app.twin import TwinAddresses


def build_twin_addresses(session: Session) -> TwinAddresses:
    return TwinAddresses(session)
