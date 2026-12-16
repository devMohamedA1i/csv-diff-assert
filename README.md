# qa-csv-diff-assert

Floating-point-tolerant CSV/table assertion helper producing clear row/column diff reports (positional or key-matched). A Python package for property testing, fuzzing, and load simulation that runs locally, with a test suite designed to pass completely offline.

## Problem

Golden CSVs drift by float noise and row order. This differ compares cells with abs/rel tolerances and matches rows by key when order is irrelevant.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Diff with tolerances:

```bash
qa-csv-diff-assert expected.csv actual.csv --key id --abs-tol 0.001 --json
```

3. Positional comparison:

```bash
qa-csv-diff-assert expected.csv actual.csv
```

## Architecture

Numeric cells compare within `abs_tol + rel_tol*|expected|`; other cells compare as strings. Key mode reports missing/extra rows and per-cell diffs keyed by the key column; positional mode reports row counts and indexed cells.

## Usage

```python
from qa_csv_diff_assert import assert_csv_equal

assert_csv_equal(expected, actual, key_column="id", abs_tol=1e-6)
```

CLI flags: positional `expected` and `actual`, `--abs-tol`, `--rel-tol`, `--key`, and `--json`. Exit `1` on diffs.

## License

Apache-2.0. See [LICENSE](LICENSE).
