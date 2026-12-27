"""Small serializable result models."""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class ColumnProfile:
    name: str
    inferred_type: str
    non_null_count: int
    null_count: int
    unique_count: int


@dataclass
class ProfileReport:
    source: str
    row_count: int
    column_count: int
    duplicate_rows: int
    columns: list[ColumnProfile]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
