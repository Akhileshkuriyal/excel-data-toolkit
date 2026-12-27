# Excel Data Toolkit

[![Tests](https://github.com/Akhileshkuriyal/excel-data-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/Akhileshkuriyal/excel-data-toolkit/actions/workflows/tests.yml)

A lightweight Python toolkit for **profiling, cleaning, validating, and comparing CSV and Excel datasets**.

Built for practical data-quality workflows, with both a Python API and a command-line interface.

**Project status:** Early development · `v0.1.0`

APIs may evolve as the project develops.

## Features

- **Dataset profiling:** Inspect row counts, columns, missing values, unique values, duplicate rows, and inferred data types.
- **Data cleaning:** Normalize column names and trim whitespace from text values.
- **Data validation:** Check required columns and non-nullable fields.
- **Dataset comparison:** Compare two files using a unique key and identify added, removed, and modified records.
- **JSON reports:** Export machine-readable profiling and comparison results.
- **CSV and Excel support:** Work with CSV files and Excel workbooks.
- **Flexible usage:** Use the toolkit programmatically or through the command line.

## Installation

Python 3.10 or newer is required.

Clone the repository:

```bash
git clone https://github.com/Akhileshkuriyal/excel-data-toolkit.git
cd excel-data-toolkit
```

Install in editable mode:

```bash
python -m pip install -e .
```

### Optional Excel support

Excel workbook support requires OpenPyXL:

```bash
python -m pip install -e ".[excel]"
```

## Quick start

### 1. Profile a dataset

```python
from excel_data_toolkit import profile_file

report = profile_file("examples/sample_customers.csv")

print(report.to_dict())
```

### 2. Clean a CSV file

```python
from excel_data_toolkit import clean_csv

clean_csv(
    "raw.csv",
    "cleaned.csv",
    normalize_headers=True,
    trim_values=True,
)
```

Cleaning writes the processed data to a separate output file, leaving the original file unchanged.

### 3. Compare two datasets

```python
from excel_data_toolkit import compare_files

result = compare_files(
    "old.csv",
    "new.csv",
    key="customer_id",
)

print(result)
```

The comparison identifies records that have been added, removed, or changed.

## Command-line interface

The toolkit provides the `excel-toolkit` command.

### Profile a dataset

```bash
excel-toolkit profile data.csv --output profile.json
```

### Clean a CSV file

```bash
excel-toolkit clean raw.csv cleaned.csv \
    --normalize-headers \
    --trim-values
```

### Compare two datasets

```bash
excel-toolkit compare old.csv new.csv \
    --key customer_id \
    --output diff.json
```

### Work with Excel files

Install the optional Excel dependency and specify a worksheet when required:

```bash
excel-toolkit profile data.xlsx --sheet Sheet1
```

Worksheet selection supports names and zero-based indexes.

Run the following to see available commands and options:

```bash
excel-toolkit --help
```

## Sample data

The repository includes a sample customer dataset in:

`examples/sample_customers.csv`

You can use it to explore the profiling and cleaning functionality without preparing your own dataset.

## Development and testing

Install the development dependencies:

```bash
python -m pip install -e ".[dev,excel]"
```

Run the test suite with coverage:

```bash
python -m pytest --cov=excel_data_toolkit --cov-report=term-missing
```

Run code-quality checks:

```bash
ruff check .
```

The project uses GitHub Actions to run automated tests across Python 3.10, 3.11, and 3.12.

## Project structure

```text
excel-data-toolkit/
├── .github/
│   └── workflows/
│       └── tests.yml
├── examples/
│   └── sample_customers.csv
├── src/
│   └── excel_data_toolkit/
│       ├── __init__.py
│       ├── cli.py
│       ├── cleaning.py
│       ├── comparison.py
│       ├── io.py
│       ├── models.py
│       ├── profiling.py
│       └── validation.py
├── tests/
│   └── test_toolkit.py
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
└── README.md
```

## Scope and limitations

Excel Data Toolkit is designed for local data-quality and analysis workflows. It is not intended to replace a full ETL platform or enterprise data-processing system.

- Files are processed locally; the toolkit does not upload datasets to external services.
- CSV encoding defaults to UTF-8.
- Alternative encodings can be specified through the Python API.
- Comparison keys should uniquely identify records for meaningful results.
- Excel support is optional and requires OpenPyXL.

## Contributing

Contributions are welcome, including bug reports, feature suggestions, documentation improvements, and additional tests.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.