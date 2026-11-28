#!/usr/bin/env python3
"""Validate a reproduction contract's required fields."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REQUIRED = ["paper", "repo", "environment", "data", "seeds", "commands", "metrics", "model_selection", "expected", "artifacts", "evidence"]


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate repro/<slug>/00_meta/repro_contract.json")
    ap.add_argument("paper_dir")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    p = Path(args.paper_dir) / "00_meta" / "repro_contract.json"
    if not p.exists():
        print(f"[error] missing {p}", file=sys.stderr)
        return 2
    d = json.loads(p.read_text(encoding="utf-8"))
    problems = []
    for key in REQUIRED:
        if key not in d or d[key] in (None, "", [], {}):
            problems.append(f"missing/empty: {key}")
    for i, m in enumerate(d.get("metrics", [])):
        if not m.get("name") or not m.get("source"):
            problems.append(f"metrics[{i}] needs name/source")
    for i, e in enumerate(d.get("evidence", [])):
        if not e.get("claim") or not e.get("source"):
            problems.append(f"evidence[{i}] needs claim/source")
    for i, seed in enumerate(d.get("seeds", [])):
        if not isinstance(seed, int):
            problems.append(f"seeds[{i}] is not int")
    if len(d.get("seeds", [])) < 3:
        problems.append("seeds < 3 (multi-seed is required for L2+)")
    if problems:
        print("[warn] contract problems:")
        for x in problems:
            print("  -", x)
        if args.strict:
            return 1
    else:
        print("[ok] contract fields complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
