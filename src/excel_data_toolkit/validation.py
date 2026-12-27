"""Schema validation helpers."""

from typing import Any


def validate_columns(headers: list[str], rows: list[dict[str, Any]], *,
                     required: list[str], non_nullable: list[str] | None = None
                     ) -> list[str]:
    """Return human-readable validation errors; an empty list means valid."""
    errors = []
    available = set(headers)
    for column in required:
        if column not in available:
            errors.append(f"Missing required column: {column}")
    for column in non_nullable or []:
        if column not in available:
            errors.append(f"Cannot check non-null rule; column is missing: {column}")
            continue
        for index, row in enumerate(rows, start=2):
            if row.get(column) is None or row.get(column) == "":
                errors.append(f"Null value in '{column}' at row {index}")
    return errors
