"""Tools for profiling, cleaning, validating, and comparing tabular data."""

from .cleaning import clean_csv
from .comparison import compare_files
from .io import read_table
from .profiling import profile_file
from .validation import validate_columns

__all__ = ["clean_csv", "compare_files", "profile_file", "read_table", "validate_columns"]
__version__ = "0.1.0"
