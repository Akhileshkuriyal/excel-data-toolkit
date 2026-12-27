import csv

import pytest

from excel_data_toolkit import clean_csv, compare_files, profile_file, validate_columns


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def test_profile_counts_nulls_and_duplicates(tmp_path):
    path = tmp_path / "data.csv"
    write_csv(path, [{"id": "1", "name": "Ada"}, {"id": "1", "name": "Ada"},
                     {"id": "2", "name": ""}])
    report = profile_file(path)
    assert report.row_count == 3
    assert report.duplicate_rows == 1
    assert report.columns[1].null_count == 1


def test_clean_csv_normalizes_and_trims(tmp_path):
    source, target = tmp_path / "raw.csv", tmp_path / "clean.csv"
    source.write_text("Customer Name, City\n Ada , Delhi \n", encoding="utf-8")
    assert clean_csv(source, target, normalize_headers=True, trim_values=True) == 1
    assert target.read_text(encoding="utf-8").splitlines() == [
        "customer_name,city", "Ada,Delhi"
    ]


def test_validate_columns_reports_missing_and_null():
    errors = validate_columns(["id", "name"], [{"id": "1", "name": ""}],
                              required=["id", "email"], non_nullable=["name"])
    assert "Missing required column: email" in errors
    assert any("Null value" in error for error in errors)


def test_compare_files_detects_all_change_types(tmp_path):
    old, new = tmp_path / "old.csv", tmp_path / "new.csv"
    write_csv(old, [{"id": "1", "city": "Delhi"}, {"id": "2", "city": "Pune"}])
    write_csv(new, [{"id": "1", "city": "Mumbai"}, {"id": "3", "city": "Jaipur"}])
    result = compare_files(old, new, key="id")
    assert len(result["added"]) == 1
    assert len(result["removed"]) == 1
    assert len(result["changed"]) == 1


def test_compare_rejects_duplicate_keys(tmp_path):
    old, new = tmp_path / "old.csv", tmp_path / "new.csv"
    write_csv(old, [{"id": "1"}, {"id": "1"}])
    write_csv(new, [{"id": "1"}])
    with pytest.raises(ValueError, match="Duplicate key"):
        compare_files(old, new, key="id")
def test_profile_infers_numeric_csv_columns(tmp_path):
    path = tmp_path / "numeric.csv"

    write_csv(path, [
        {"name": "Ada", "annual_spend": "1250.50"},
        {"name": "Grace", "annual_spend": "980.00"},
    ])

    report = profile_file(path)

    assert report.columns[1].inferred_type == "numeric"

def create_excel_workbook(path):
    from openpyxl import Workbook

    workbook = Workbook()

    first = workbook.active
    first.title = "Customers"
    first.append(["id", "name"])
    first.append([1, "Ada"])

    second = workbook.create_sheet("Sales")
    second.append(["id", "amount"])
    second.append([101, 2500])

    workbook.save(path)


def test_profile_selects_excel_sheet_by_name(tmp_path):
    path = tmp_path / "data.xlsx"
    create_excel_workbook(path)

    report = profile_file(path, sheet="Sales")

    assert report.row_count == 1
    assert report.columns[0].name == "id"
    assert report.columns[1].name == "amount"


def test_profile_selects_excel_sheet_by_index(tmp_path):
    path = tmp_path / "data.xlsx"
    create_excel_workbook(path)

    report = profile_file(path, sheet=1)

    assert report.row_count == 1
    assert report.columns[1].name == "amount"


def test_profile_defaults_to_first_excel_sheet(tmp_path):
    path = tmp_path / "data.xlsx"
    create_excel_workbook(path)

    report = profile_file(path)

    assert report.row_count == 1
    assert report.columns[1].name == "name"
def test_clean_rejects_same_source_and_destination(tmp_path):
    path = tmp_path / "customers.csv"
    original_content = "name,city\nAda,London\n"
    path.write_text(original_content, encoding="utf-8")

    with pytest.raises(ValueError, match="must be different"):
        clean_csv(path, path, trim_values=True)

    assert path.read_text(encoding="utf-8") == original_content

def test_compare_preserves_input_order(tmp_path):
    old_file = tmp_path / "old.csv"
    new_file = tmp_path / "new.csv"

    old_file.write_text(
        "id,name\n"
        "3,Charlie\n"
        "1,Alice\n"
        "2,Bob\n"
        "5,Eve\n",
        encoding="utf-8",
    )

    new_file.write_text(
        "id,name\n"
        "4,David\n"
        "3,Charles\n"
        "1,Alicia\n"
        "6,Frank\n",
        encoding="utf-8",
    )

    result = compare_files(old_file, new_file, key="id")

    assert [row["id"] for row in result["added"]] == ["4", "6"]
    assert [row["id"] for row in result["removed"]] == ["2", "5"]
    assert [row["key"] for row in result["changed"]] == ["3", "1"]

from excel_data_toolkit.cli import main, parse_sheet


def test_parse_sheet_converts_numeric_index():
    assert parse_sheet("0") == 0
    assert parse_sheet("2") == 2


def test_parse_sheet_keeps_worksheet_name():
    assert parse_sheet("Sales") == "Sales"


def test_cli_profile_prints_json(tmp_path, monkeypatch, capsys):
    path = tmp_path / "data.csv"
    write_csv(path, [{"id": "1", "name": "Ada"}])

    monkeypatch.setattr(
        "sys.argv", ["excel-toolkit", "profile", str(path)]
    )

    main()

    output = capsys.readouterr().out
    assert '"row_count": 1' in output


def test_cli_profile_writes_json_file(tmp_path, monkeypatch):
    path = tmp_path / "data.csv"
    output = tmp_path / "report.json"
    write_csv(path, [{"id": "1", "name": "Ada"}])

    monkeypatch.setattr(
        "sys.argv",
        ["excel-toolkit", "profile", str(path), "--output", str(output)],
    )

    main()

    assert output.exists()
    assert '"row_count": 1' in output.read_text(encoding="utf-8")


def test_cli_clean_prints_confirmation(tmp_path, monkeypatch, capsys):
    source = tmp_path / "raw.csv"
    target = tmp_path / "clean.csv"
    source.write_text("name\n Ada \n", encoding="utf-8")

    monkeypatch.setattr(
        "sys.argv",
        ["excel-toolkit", "clean", str(source), str(target), "--trim-values"],
    )

    main()

    assert target.exists()
    assert "Wrote 1 rows" in capsys.readouterr().out


def test_cli_compare_prints_json(tmp_path, monkeypatch, capsys):
    old = tmp_path / "old.csv"
    new = tmp_path / "new.csv"
    write_csv(old, [{"id": "1", "city": "Delhi"}])
    write_csv(new, [{"id": "2", "city": "Mumbai"}])

    monkeypatch.setattr(
        "sys.argv",
        ["excel-toolkit", "compare", str(old), str(new), "--key", "id"],
    )

    main()

    output = capsys.readouterr().out
    assert '"added"' in output
    assert '"removed"' in output

def test_read_table_handles_empty_csv(tmp_path):
    from excel_data_toolkit.io import read_table

    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")

    headers, rows = read_table(path)

    assert headers == []
    assert rows == []


def test_read_table_reports_missing_openpyxl(tmp_path, monkeypatch):
    import builtins

    from excel_data_toolkit.io import read_table

    path = tmp_path / "data.xlsx"
    original_import = builtins.__import__

    def import_without_openpyxl(name, *args, **kwargs):
        if name == "openpyxl":
            raise ImportError("Simulated missing dependency")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", import_without_openpyxl)

    with pytest.raises(RuntimeError, match="Excel support requires openpyxl"):
        read_table(path)


def test_read_table_handles_empty_excel_sheet(tmp_path):
    from openpyxl import Workbook

    from excel_data_toolkit.io import read_table

    path = tmp_path / "empty.xlsx"
    workbook = Workbook()
    workbook.save(path)
    workbook.close()

    headers, rows = read_table(path)

    assert headers == []
    assert rows == []


def test_read_table_rejects_unsupported_file_type(tmp_path):
    from excel_data_toolkit.io import read_table

    path = tmp_path / "data.txt"
    path.write_text("sample", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file type"):
        read_table(path)

def test_infer_type_returns_empty_for_null_values():
    from excel_data_toolkit.profiling import _infer_type

    assert _infer_type([None, ""]) == "empty"


def test_infer_type_recognizes_boolean_values():
    from excel_data_toolkit.profiling import _infer_type

    assert _infer_type([True, False]) == "boolean"


def test_infer_type_does_not_treat_booleans_as_numbers():
    from excel_data_toolkit.profiling import _infer_type

    assert _infer_type([True, "1"]) == "text/mixed"


def test_infer_type_handles_other_object_types():
    from excel_data_toolkit.profiling import _infer_type

    assert _infer_type([object()]) == "text/mixed"


def test_infer_type_recognizes_date_values():
    from datetime import date

    from excel_data_toolkit.profiling import _infer_type

    assert _infer_type([date(2026, 12, 28)]) == "date/datetime"

def test_validate_columns_reports_missing_non_nullable_column():
    errors = validate_columns(
        ["id", "name"],
        [{"id": "1", "name": "Ada"}],
        required=["id"],
        non_nullable=["email"],
    )

    assert errors == [
        "Cannot check non-null rule; column is missing: email"
    ]


def test_validate_columns_returns_no_errors_for_valid_data():
    errors = validate_columns(
        ["id", "name"],
        [{"id": "1", "name": "Ada"}],
        required=["id", "name"],
        non_nullable=["id", "name"],
    )

    assert errors == []

def test_clean_csv_rejects_empty_file_without_headers(tmp_path):
    source = tmp_path / "empty.csv"
    destination = tmp_path / "clean.csv"
    source.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="must contain a header row"):
        clean_csv(source, destination)

    assert not destination.exists()


def test_clean_csv_rejects_duplicate_normalized_headers(tmp_path):
    source = tmp_path / "duplicate_headers.csv"
    destination = tmp_path / "clean.csv"
    source.write_text(
        "Customer Name,customer-name\nAda,Ada\n",
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Header normalization produced duplicate column names",
    ):
        clean_csv(source, destination, normalize_headers=True)

    assert not destination.exists()

def test_compare_rejects_missing_key_in_old_dataset(tmp_path):
    old = tmp_path / "old.csv"
    new = tmp_path / "new.csv"

    old.write_text("name\nAda\n", encoding="utf-8")
    new.write_text("id,name\n1,Ada\n", encoding="utf-8")

    with pytest.raises(ValueError, match="missing from old dataset"):
        compare_files(old, new, key="id")


def test_compare_rejects_missing_key_in_new_dataset(tmp_path):
    old = tmp_path / "old.csv"
    new = tmp_path / "new.csv"

    old.write_text("id,name\n1,Ada\n", encoding="utf-8")
    new.write_text("name\nAda\n", encoding="utf-8")

    with pytest.raises(ValueError, match="missing from new dataset"):
        compare_files(old, new, key="id")


def test_compare_rejects_blank_keys(tmp_path):
    old = tmp_path / "old.csv"
    new = tmp_path / "new.csv"

    old.write_text("id,name\n,Ada\n", encoding="utf-8")
    new.write_text("id,name\n1,Ada\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Blank key 'id' found in old dataset"):
        compare_files(old, new, key="id")

def test_cli_module_runs_as_direct_script(tmp_path, monkeypatch, capsys):
    import runpy
    import sys

    path = tmp_path / "data.csv"
    write_csv(path, [{"id": "1", "name": "Ada"}])

    monkeypatch.setattr(
        "sys.argv",
        ["excel-toolkit", "profile", str(path)],
    )

    monkeypatch.delitem(sys.modules, "excel_data_toolkit.cli", raising=False)

    runpy.run_module(
        "excel_data_toolkit.cli",
        run_name="__main__",
    )

    assert '"row_count": 1' in capsys.readouterr().out