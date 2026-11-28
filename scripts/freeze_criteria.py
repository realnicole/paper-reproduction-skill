#!/usr/bin/env python3
"""Freeze pre-registered success criteria into the repro contract (hash).

Refuses to silently overwrite an existing freeze; use --amend with a reason to
record a deliberate post-hoc change.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="Freeze success_criteria.md into repro_contract.json.")
    ap.add_argument("paper_dir")
    ap.add_argument("--amend", action="store_true", help="allow changing an existing freeze")
    ap.add_argument("--reason", default="", help="required with --amend")
    args = ap.parse_args()
    paper = Path(args.paper_dir)
    criteria = paper / "00_meta" / "success_criteria.md"
    contract = paper / "00_meta" / "repro_contract.json"
    if not criteria.exists():
        print(f"[error] missing {criteria}", file=sys.stderr)
        return 2
    if not contract.exists():
        print(f"[error] missing {contract}", file=sys.stderr)
        return 2
    text = criteria.read_text(encoding="utf-8").strip()
    if len(text) < 80 or text.count("...") > 2 or "TBD" in text:
        print("[error] success_criteria.md looks empty/template; fill concrete tolerances/directions before freezing", file=sys.stderr)
        return 2
    d = json.loads(contract.read_text(encoding="utf-8"))
    h = sha256(criteria)
    old = d.get("success_criteria_hash")
    if old and old != h and not args.amend:
        print("[error] success_criteria.md changed after freeze; use --amend --reason '...' to record it", file=sys.stderr)
        return 1
    if args.amend and not args.reason:
        print("[error] --amend requires --reason", file=sys.stderr)
        return 2
    d["success_criteria_hash"] = h
    d["success_criteria_frozen_at"] = dt.datetime.now().isoformat(timespec="seconds")
    if args.amend:
        d.setdefault("success_criteria_amendments", []).append({
            "at": d["success_criteria_frozen_at"],
            "reason": args.reason,
            "previous_hash": old,
            "new_hash": h,
        })
    contract.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] frozen {criteria} -> {contract}")
    print(f"     hash={h}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
