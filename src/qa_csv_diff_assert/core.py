"""Float-tolerant CSV/table assertion with row/column diff reports."""

from __future__ import annotations

import csv
import io


def _is_number(value):
    try:
        float(str(value))
        return True
    except (TypeError, ValueError):
        return False


def parse_csv(text):
    reader = csv.DictReader(io.StringIO(str(text)))
    rows = []
    for row in reader:
        rows.append({k: (v if v is not None else "") for k, v in row.items()})
    return rows, list(reader.fieldnames or [])


def _close(a, b, abs_tol, rel_tol):
    fa, fb = float(a), float(b)
    return abs(fa - fb) <= abs_tol + rel_tol * abs(fb)


def compare_csv(expected_text, actual_text, abs_tol=1e-9, rel_tol=0.0, key_column=None):
    expected, exp_cols = parse_csv(expected_text)
    actual, act_cols = parse_csv(actual_text)
    diffs = []
    if exp_cols != act_cols:
        diffs.append({"type": "columns", "expected": exp_cols, "actual": act_cols})
    if key_column:
        exp_by_key = {str(r.get(key_column)): r for r in expected}
        act_by_key = {str(r.get(key_column)): r for r in actual}
        for key in sorted(set(exp_by_key) | set(act_by_key)):
            if key not in act_by_key:
                diffs.append({"type": "missing-row", "key": key})
                continue
            if key not in exp_by_key:
                diffs.append({"type": "extra-row", "key": key})
                continue
            for col in exp_cols:
                if col == key_column:
                    continue
                ev, av = exp_by_key[key].get(col, ""), act_by_key[key].get(col, "")
                if _is_number(ev) and _is_number(av):
                    if not _close(ev, av, abs_tol, rel_tol):
                        diffs.append(
                            {
                                "type": "cell",
                                "key": key,
                                "column": col,
                                "expected": ev,
                                "actual": av,
                            }
                        )
                elif str(ev) != str(av):
                    diffs.append(
                        {"type": "cell", "key": key, "column": col, "expected": ev, "actual": av}
                    )
    else:
        if len(expected) != len(actual):
            diffs.append({"type": "row-count", "expected": len(expected), "actual": len(actual)})
        for i, (exp_row, act_row) in enumerate(zip(expected, actual, strict=False)):
            for col in exp_cols:
                if col not in act_cols:
                    continue
                ev, av = exp_row.get(col, ""), act_row.get(col, "")
                if _is_number(ev) and _is_number(av):
                    if not _close(ev, av, abs_tol, rel_tol):
                        diffs.append(
                            {"type": "cell", "row": i, "column": col, "expected": ev, "actual": av}
                        )
                elif str(ev) != str(av):
                    diffs.append(
                        {"type": "cell", "row": i, "column": col, "expected": ev, "actual": av}
                    )
    return {
        "ok": not diffs,
        "diffs": diffs,
        "expected_rows": len(expected),
        "actual_rows": len(actual),
    }


def assert_csv_equal(expected_text, actual_text, **kwargs):
    report = compare_csv(expected_text, actual_text, **kwargs)
    if not report["ok"]:
        lines = [f"CSV mismatch ({len(report['diffs'])} diffs):"]
        for diff in report["diffs"][:20]:
            lines.append(f"  {diff}")
        raise AssertionError("\n".join(lines))
    return report
