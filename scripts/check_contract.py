#!/usr/bin/env python3
"""Validate a reproduction contract, with gates tied to the target level."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REQUIRED = ["target_level", "paper", "repo", "environment", "data", "seeds", "commands", "metrics", "model_selection", "expected", "artifacts", "evidence"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate repro/<slug>/00_meta/repro_contract.json")
    ap.add_argument("paper_dir")
    ap.add_argument("--level", default="", help="L0/L1/L2/L3/L4; default: meta.json target_level")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    paper = Path(args.paper_dir)
    p = paper / "00_meta" / "repro_contract.json"
    if not p.exists():
        print(f"[error] missing {p}", file=sys.stderr)
        return 2
    d = json.loads(p.read_text(encoding="utf-8"))
    level = args.level
    if not level:
        meta_path = paper / "00_meta" / "meta.json"
        if meta_path.exists():
            level = json.loads(meta_path.read_text(encoding="utf-8")).get("target_level", "")
    level = (level or d.get("target_level") or "").upper()
    if level in {"L0-L4", "L0–L4"}:
        level = "L2"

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

    seeds = d.get("seeds", [])
    if level in {"", "L2", "L3", "L4"} and len(seeds) < 3:
        problems.append(f"seeds < 3 for level {level or 'unknown'}; L0/L1 may use 1")
    if level in {"L0", "L1"} and len(seeds) < 1:
        problems.append("seeds empty")

    frozen = d.get("success_criteria_hash")
    criteria = paper / "00_meta" / "success_criteria.md"
    if frozen:
        if not criteria.exists():
            problems.append("success_criteria_hash set but 00_meta/success_criteria.md missing")
        elif sha256(criteria) != frozen:
            problems.append("success_criteria.md changed after freeze (pre-registration violated); record an amendment or re-freeze")
    elif level in {"L2", "L3", "L4"}:
        problems.append("success_criteria_hash missing for L2+; run scripts/freeze_criteria.py after filling criteria")

    print(f"[info] level: {level or 'unknown'}; seeds: {len(seeds)}; frozen: {bool(frozen)}")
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
