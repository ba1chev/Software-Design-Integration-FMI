from typing import Any

from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.harmonise.harmonise_config import BATCH_SIZE


class HarmoniseWriter:
    """The only place with the insert-or-update logic of the harmonisation. Rows are
    upserted in batches by the primary key of the table, so a step can be run again
    after new data arrives without duplicates, and the session is committed once all
    batches are written."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def upsert(self, model: Any, rows: list[dict[str, Any]]) -> int:
        table = model.__table__
        keys = [column.name for column in table.primary_key.columns]
        # PostgreSQL rejects a batch that updates the
        # same row twice, so the last row of a key wins.
        unique = list({tuple(row[k] for k in keys): row for row in rows}.values())

        for start in range(0, len(unique), BATCH_SIZE):
            statement = insert(table).values(unique[start:start + BATCH_SIZE])
            updates = {
                column.name: statement.excluded[column.name]
                for column in table.columns if column.name not in keys
            }
            self._session.execute(
                statement.on_conflict_do_update(index_elements=keys, set_=updates)
            )

        self._session.commit()
        return len(unique)
