"""Key-based dataset comparison."""

from pathlib import Path
from typing import Any

from .io import read_table


def compare_files(old_path: str | Path, new_path: str | Path, *, key: str,
                  encoding: str = "utf-8") -> dict[str, Any]:
    """Compare two files by a unique key and return added/removed/changed rows."""
    old_headers, old_rows = read_table(old_path, encoding=encoding)
    new_headers, new_rows = read_table(new_path, encoding=encoding)
    for label, headers in (("old", old_headers), ("new", new_headers)):
        if key not in headers:
            raise ValueError(f"Key '{key}' is missing from {label} dataset")

    def index_rows(rows: list[dict[str, Any]], label: str) -> dict[Any, dict[str, Any]]:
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
    added = [new_index[item] for item in new_index.keys() - old_index.keys()]
    removed = [old_index[item] for item in old_index.keys() - new_index.keys()]
    changed = []
    for item in old_index.keys() & new_index.keys():
        differences = {
            column: {"old": old_index[item].get(column), "new": new_index[item].get(column)}
            for column in sorted(set(old_headers) | set(new_headers))
            if old_index[item].get(column) != new_index[item].get(column)
        }
        if differences:
            changed.append({"key": item, "changes": differences})
    return {"key": key, "added": added, "removed": removed, "changed": changed}
