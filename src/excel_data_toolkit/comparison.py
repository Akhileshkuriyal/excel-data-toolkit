
"""Key-based dataset comparison."""

from pathlib import Path
from typing import Any

from .io import read_table


def compare_files(
    old_path: str | Path,
    new_path: str | Path,
    *,
    key: str,
    encoding: str = "utf-8",
) -> dict[str, Any]:
    """Compare two files by a unique key and return added/removed/changed rows."""
    old_headers, old_rows = read_table(old_path, encoding=encoding)
    new_headers, new_rows = read_table(new_path, encoding=encoding)

    for label, headers in (("old", old_headers), ("new", new_headers)):
        if key not in headers:
            raise ValueError(f"Key '{key}' is missing from {label} dataset")

    def index_rows(
        rows: list[dict[str, Any]], label: str
    ) -> dict[Any, dict[str, Any]]:
        indexed = {}

        for row in rows:
            value = row.get(key)

            if value in (None, ""):
                raise ValueError(f"Blank key '{key}' found in {label} dataset")

            if value in indexed:
                raise ValueError(f"Duplicate key '{value}' found in {label} dataset")

            indexed[value] = row

        return indexed

    old_index = index_rows(old_rows, "old")
    new_index = index_rows(new_rows, "new")

    added = [
        row for row in new_rows
        if row[key] not in old_index
    ]

    removed = [
        row for row in old_rows
        if row[key] not in new_index
    ]

    changed = []

    columns = sorted(set(old_headers) | set(new_headers))

    for new_row in new_rows:
        item = new_row[key]

        if item not in old_index:
            continue

        old_row = old_index[item]

        differences = {
            column: {
                "old": old_row.get(column),
                "new": new_row.get(column),
            }
            for column in columns
            if old_row.get(column) != new_row.get(column)
        }

        if differences:
            changed.append({
                "key": item,
                "changes": differences,
            })

    return {
        "key": key,
        "added": added,
        "removed": removed,
        "changed": changed,
    }
