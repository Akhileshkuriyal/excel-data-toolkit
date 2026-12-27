
"""Non-destructive CSV cleaning utilities."""

import csv
from pathlib import Path


def _normalized_header(value: str) -> str:
    return "_".join(value.strip().lower().replace("-", " ").split())


def clean_csv(
    source: str | Path,
    destination: str | Path,
    *,
    normalize_headers: bool = False,
    trim_values: bool = False,
    encoding: str = "utf-8",
) -> int:
    """Write a cleaned CSV and return the number of data rows written."""
    source_path = Path(source)
    destination_path = Path(destination)

    if source_path.resolve() == destination_path.resolve():
        raise ValueError("Input and output paths must be different.")

    with source_path.open("r", encoding=encoding, newline="") as input_file:
        reader = csv.DictReader(input_file)

        if reader.fieldnames is None:
            raise ValueError("CSV file must contain a header row")

        original_headers = reader.fieldnames
        headers = [
            _normalized_header(name) if normalize_headers else name
            for name in original_headers
        ]

        if len(set(headers)) != len(headers):
            raise ValueError("Header normalization produced duplicate column names")

        count = 0

        with destination_path.open(
            "w", encoding=encoding, newline=""
        ) as output_file:
            writer = csv.DictWriter(output_file, fieldnames=headers)
            writer.writeheader()

            for row in reader:
                cleaned = {}

                for old, new in zip(original_headers, headers):
                    value = row.get(old)
                    cleaned[new] = (
                        value.strip()
                        if trim_values and value is not None
                        else value
                    )

                writer.writerow(cleaned)
                count += 1

    return count
