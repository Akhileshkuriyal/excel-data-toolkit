"""Input helpers for CSV and Excel files."""

from pathlib import Path
from typing import Any


def read_table(path: str | Path, *, sheet: str | int | None = None,
               encoding: str = "utf-8") -> tuple[list[str], list[dict[str, Any]]]:
    """Read a CSV or Excel sheet into column names and row dictionaries."""
    source = Path(path)
    suffix = source.suffix.lower()

    if suffix == ".csv":
        import csv

        with source.open("r", encoding=encoding, newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                return [], []
            return list(reader.fieldnames), [dict(row) for row in reader]

    if suffix in {".xlsx", ".xlsm"}:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise RuntimeError(
                "Excel support requires openpyxl. Install with: "
                "python -m pip install 'excel-data-toolkit[excel]'"
            ) from exc

        workbook = load_workbook(source, read_only=True, data_only=True)
        try:
            worksheet = workbook[sheet] if isinstance(sheet, str) else (
                workbook.worksheets[sheet or 0]
            )
            iterator = worksheet.iter_rows(values_only=True)
            first = next(iterator, None)
            if first is None:
                return [], []
            headers = [str(value) if value is not None else "" for value in first]
            rows = []
            for values in iterator:
                padded = list(values[:len(headers)]) + [None] * max(0, len(headers) - len(values))
                rows.append(dict(zip(headers, padded)))
            return headers, rows
        finally:
            workbook.close()

    raise ValueError(f"Unsupported file type: {suffix or '(no extension)'}")
