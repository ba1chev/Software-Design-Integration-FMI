import re

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.twin.twin_address import TwinAddress
from app.twin.twin_config import ADDRESS_STOP_WORDS, ADDRESSES_QUERY, ADDRESSES_SHOWN
from app.twin.twin_config import CURRENT_STATES


class TwinAddresses:
    """Address lookup of the twin: finds census addresses by street and number as
    people write them, such as "Младост 3 бл. 351" or "ул. Беласица 5", and returns
    the outages that cover them. The last number is tried as the house or block
    number first and as part of the street name second."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def search(self, query: str, limit: int = ADDRESSES_SHOWN) -> list[TwinAddress]:
        tokens = [
            token for token in re.findall(r"[0-9A-ZА-Я]+", query.upper())
            if token not in ADDRESS_STOP_WORDS
        ]
        if not tokens:
            return []

        params: dict = {"states": list(CURRENT_STATES), "limit": limit}
        number_index = max(
            (i for i, token in enumerate(tokens) if any(c.isdigit() for c in token)),
            default=None
        )
        street_match = self._street(tokens, params, "s")
        number_match = "false"
        if number_index is not None:
            rest = tokens[:number_index] + tokens[number_index + 1:]
            params["number"] = f"^{tokens[number_index]}[^0-9]*$"
            number_match = "upper(a.number) ~ :number"
            if rest:
                number_match += " AND " + self._street(rest, params, "n")

        sql = ADDRESSES_QUERY.format(number_match=number_match, street_match=street_match)
        rows = self._session.execute(text(sql), params).mappings()
        return [TwinAddress(**row) for row in rows]

    def _street(self, tokens: list[str], params: dict, prefix: str) -> str:
        # Words match anywhere in the street name and
        # numbers only as whole numbers ("МЛАДОСТ 3"),
        # each through a bound parameter.
        conditions = []
        for i, token in enumerate(tokens):
            name = f"{prefix}{i}"
            if token.isdigit():
                params[name] = f"(^|[^0-9]){token}([^0-9]|$)"
                conditions.append(f"upper(a.street) ~ :{name}")
            else:
                params[name] = f"%{token}%"
                conditions.append(f"upper(a.street) LIKE :{name}")
        return " AND ".join(conditions)
