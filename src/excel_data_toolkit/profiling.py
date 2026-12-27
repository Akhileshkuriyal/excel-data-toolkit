"""Dataset profiling."""

from pathlib import Path
from typing import Any

from .io import read_table
from .models import ColumnProfile, ProfileReport


def _infer_type(values: list[Any]) -> str:
    present = [value for value in values if value is not None and value != ""]

    if not present:
        return "empty"

    if all(isinstance(value, bool) for value in present):
        return "boolean"

    def is_numeric(value: Any) -> bool:
        if isinstance(value, bool):
            return False
        if isinstance(value, (int, float)):
            return True
        if isinstance(value, str):
            try:
                float(value.strip())
                return True
            except ValueError:
                return False
        return False

    if all(is_numeric(value) for value in present):
        return "numeric"

    if all(hasattr(value, "isoformat") for value in present):
        return "date/datetime"

    return "text/mixed"


def profile_file(path: str | Path, *, sheet: str | int | None = None,
                 encoding: str = "utf-8") -> ProfileReport:
    """Return a structural and quality profile for a CSV or Excel file."""
    headers, rows = read_table(path, sheet=sheet, encoding=encoding)
    duplicate_count = len(rows) - len({tuple(sorted(row.items())) for row in rows})
    columns = []
    for header in headers:
        values = [row.get(header) for row in rows]
        null_count = sum(value is None or value == "" for value in values)
        columns.append(ColumnProfile(
            name=header,
            inferred_type=_infer_type(values),
            non_null_count=len(rows) - null_count,
            null_count=null_count,
            unique_count=len({repr(value) for value in values if value is not None and value != ""}),
        ))
    return ProfileReport(str(path), len(rows), len(headers), duplicate_count, columns)
