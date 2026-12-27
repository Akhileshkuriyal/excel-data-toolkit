
"""Command-line interface."""

import argparse
import json
from pathlib import Path

from .cleaning import clean_csv
from .comparison import compare_files
from .profiling import profile_file


def parse_sheet(value: str) -> str | int:
    """Convert numeric sheet arguments to zero-based worksheet indices."""
    try:
        return int(value)
    except ValueError:
        return value


def main() -> None:
    parser = argparse.ArgumentParser(prog="excel-toolkit")
    commands = parser.add_subparsers(dest="command", required=True)

    profile = commands.add_parser("profile", help="Profile a CSV or Excel file")
    profile.add_argument("input")
    profile.add_argument("--output")
    profile.add_argument(
        "--sheet",
        type=parse_sheet,
        help="Excel worksheet name or zero-based index (default: first sheet)",
    )

    clean = commands.add_parser("clean", help="Clean a CSV file")
    clean.add_argument("input")
    clean.add_argument("output")
    clean.add_argument("--normalize-headers", action="store_true")
    clean.add_argument("--trim-values", action="store_true")

    compare = commands.add_parser("compare", help="Compare two datasets by key")
    compare.add_argument("old")
    compare.add_argument("new")
    compare.add_argument("--key", required=True)
    compare.add_argument("--output")

    args = parser.parse_args()

    if args.command == "profile":
        result = profile_file(args.input, sheet=args.sheet).to_dict()

    elif args.command == "clean":
        count = clean_csv(
            args.input,
            args.output,
            normalize_headers=args.normalize_headers,
            trim_values=args.trim_values,
        )
        print(f"Wrote {count} rows to {args.output}")
        return

    else:
        result = compare_files(args.old, args.new, key=args.key)

    rendered = json.dumps(result, indent=2, default=str)

    if getattr(args, "output", None):
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
