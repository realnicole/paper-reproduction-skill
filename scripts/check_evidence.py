#!/usr/bin/env python3
"""Check that every metric row has a valid evidence source.

Source conventions:
- file:path or path: local file, must exist (relative to the paper dir)
- paper:..., ref:..., url:..., table:...: external citation, only non-empty
- anything else: treated as a local path; if missing, it is an error
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REF_PREFIXES = ("paper:", "ref:", "url:", "table:", "doi:", "arxiv:")
FILE_PREFIXES = ("file:", "path:")


def main() -> int:
    ap = argparse.ArgumentParser(description="Check metrics.csv evidence sources.")
    ap.add_argument("paper", help="path to repro/<slug>")
    ap.add_argument("--strict", action="store_true")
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
            low = source.lower()
            if low.startswith(REF_PREFIXES):
                if not source.split(":", 1)[1].strip():
                    problems.append(f"line {i}: {metric}: empty reference source")
                continue
            p = source
            if low.startswith(FILE_PREFIXES):
                p = source.split(":", 1)[1].strip()
            elif ":" in source and not (len(source) > 1 and source[1] == ":"):
                # unknown prefix: do not silently accept it
                problems.append(f"line {i}: {metric}: unknown source prefix; use file: or paper:/ref:")
                continue
            candidate = Path(p)
            if not candidate.is_absolute():
                candidate = paper / candidate
            if not candidate.exists():
                problems.append(f"line {i}: {metric}: file source not found: {source}")

    print(f"[info] paper: {paper}")
    print(f"[info] metric rows: {rows}")
    if problems:
        print("[warn] evidence problems:")
        for x in problems:
            print("  -", x)
        if args.strict:
            return 1
    else:
        print("[ok] every metric row has a valid source (paper/file)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
