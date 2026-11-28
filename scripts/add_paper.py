#!/usr/bin/env python3
"""Append a paper entry to site/papers.json and rebuild the site."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "papers.json"
BUILD = ROOT / "scripts" / "build_site.py"


def main() -> int:
    ap = argparse.ArgumentParser(description="Append a paper entry and rebuild the site.")
    ap.add_argument("--entry", required=True, help="path to a site_entry.json file")
    args = ap.parse_args()

    entry = json.loads(Path(args.entry).read_text(encoding="utf-8"))
    if not entry.get("slug") or not entry.get("title"):
        print("[error] entry needs slug and title", file=sys.stderr)
        return 2
    papers = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []
    if any(p.get("slug") == entry["slug"] for p in papers):
        print(f"[error] slug already exists: {entry['slug']}", file=sys.stderr)
        return 2
    papers.append(entry)
    DATA.write_text(json.dumps(papers, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] appended {entry['slug']} -> {DATA}")
    return subprocess.call([sys.executable, str(BUILD)])


if __name__ == "__main__":
    raise SystemExit(main())
