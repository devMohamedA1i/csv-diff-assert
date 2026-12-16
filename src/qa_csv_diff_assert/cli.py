"""CLI for qa-csv-diff-assert."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import compare_csv


def build_parser():
    p = argparse.ArgumentParser(
        prog="qa-csv-diff-assert", description="Diff two CSVs with float tolerance."
    )
    p.add_argument("expected", type=Path)
    p.add_argument("actual", type=Path)
    p.add_argument("--abs-tol", type=float, default=1e-9)
    p.add_argument("--rel-tol", type=float, default=0.0)
    p.add_argument("--key", default=None, help="key column for row matching")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = compare_csv(
            args.expected.read_text(encoding="utf-8"),
            args.actual.read_text(encoding="utf-8"),
            abs_tol=args.abs_tol,
            rel_tol=args.rel_tol,
            key_column=args.key,
        )
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            for diff in report["diffs"]:
                print(diff)
            print(f"ok={report['ok']} diffs={len(report['diffs'])}")
        return 0 if report["ok"] else 1
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
