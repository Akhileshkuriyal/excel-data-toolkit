# Excel Data Toolkit

A practical Python toolkit for profiling, cleaning, validating, and comparing tabular data from CSV and Excel files.

**Status:** Early development (v0.1.0). APIs may evolve.

## Features

- Profile CSV and Excel workbooks: row counts, columns, missing values, duplicate rows, and inferred types.
- Normalize column names and trim whitespace in text cells.
- Validate required columns and simple nullability rules.
- Compare two tabular files by key and report added, removed, and changed records.
- Export machine-readable JSON reports.
- Use as a Python library or from the command line.

## Installation

Python 3.10 or newer is required.

```bash
python -m pip install -e .
```

Excel support is optional:

```bash
python -m pip install -e ".[excel]"
```

## Quick start

```python
from pathlib import Path
from excel_data_toolkit import profile_file, clean_csv

report = profile_file(Path("data.csv"))
print(report.to_dict())

clean_csv(
    Path("raw.csv"),
    Path("clean.csv"),
    normalize_headers=True,
    trim_values=True,
)
```

## CLI

```bash
excel-toolkit profile data.csv --output profile.json
excel-toolkit clean raw.csv cleaned.csv --normalize-headers --trim-values
excel-toolkit compare old.csv new.csv --key customer_id --output diff.json
```

For Excel files, install the optional `excel` extra and specify a sheet with `--sheet` where needed.

## Development

```bash
python -m pip install -e ".[dev,excel]"
pytest
ruff check .
```

## Scope and limitations

This project is intended for local data-quality workflows, not as a replacement for a full ETL platform. It does not upload data anywhere. CSV encoding defaults to UTF-8; pass a different encoding through the Python API when required. Comparison keys should uniquely identify rows for meaningful results.

## Contributing

Bug reports, focused improvements, documentation fixes, and tests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
