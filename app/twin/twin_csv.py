import io
import csv
from typing import Any
from datetime import datetime


class TwinCsv:
    """Writes the reports of the twin as CSV (ФИ10): one header row and one row per
    item, comma separated and UTF-8 with a byte order mark, so the Cyrillic text
    opens correctly in Excel. Dates are written in ISO 8601 with the offset, and
    missing values as empty cells."""

    def write(self, rows: list[dict[str, Any]], columns: list[str]) -> str:
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\r\n")
        writer.writerow(columns)
        for row in rows:
            writer.writerow([self._cell(row.get(column)) for column in columns])
        return "﻿" + buffer.getvalue()

    def _cell(self, value: Any) -> str:
        if value is None:
            return ""
        if isinstance(value, datetime):
            return value.isoformat()
        if isinstance(value, float):
            return f"{value:g}"
        return str(value)
