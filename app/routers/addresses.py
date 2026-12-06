from typing import Annotated

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Query

from app.twin import TwinAddress
from db.db_builders import build_database
from app.twin.twin_builders import build_twin_addresses

router = APIRouter()
# Shared database, whose get_session gives
# every request its own session.
database = build_database()


@router.get("/addresses")
def addresses(db: Annotated[Session, Depends(database.get_session)],
        q: Annotated[str, Query(min_length=2, max_length=100)],
        limit: Annotated[int, Query(ge=1, le=20)] = 10) -> list[TwinAddress]:
    """Census addresses matching a street and number, such as "Младост 3 бл. 351",
    with the outages on the map that cover them and the risk of their cell."""
    return build_twin_addresses(db).search(q, limit)
