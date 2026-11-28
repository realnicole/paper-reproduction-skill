#!/usr/bin/env python3
"""Check that every metric row has an existing evidence source."""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description="Check metrics.csv evidence sources.")
    ap.add_argument("paper", help="path to repro/<slug>")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any source is missing")
    args = ap.parse_args()

    paper = Path(args.paper).resolve()
    csv_path = paper / "05_metrics" / "metrics.csv"
    if not csv_path.exists():
        print(f"[error] missing {csv_path}", file=sys.stderr)
        return 2

    problems = []
    rows = 0
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or "source" not in reader.fieldnames:
            print("[error] metrics.csv needs a 'source' column", file=sys.stderr)
            return 2
        for i, row in enumerate(reader, start=2):
            if not any((v or "").strip() for v in row.values()):
                continue
            rows += 1
            source = (row.get("source") or "").strip()
            metric = (row.get("metric") or "").strip()
            if not source:
                problems.append(f"line {i}: {metric}: empty source")
                continue
            # allow "path#L12" / "path (line 12)"
            p = source.split("#", 1)[0].split(" (", 1)[0].strip()
            candidate = Path(p)
            if not candidate.is_absolute():
                candidate = paper / candidate
            if not candidate.exists():
                problems.append(f"line {i}: {metric}: source not found: {source}")

    print(f"[info] paper: {paper}")
    print(f"[info] metric rows: {rows}")
    if problems:
        print("[warn] evidence problems:")
        for p in problems:
            print("  -", p)
        if args.strict:
            return 1
    else:
        print("[ok] every metric row has an existing source")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
