#!/usr/bin/env python3
"""Clone the seven external research skills listed in skills_manifest.json.

The repos are not vendored into this skill. This script only clones them into a
destination directory and, for a skill that lives in a subdirectory (arxiv),
copies that subdirectory to <dest>/<id>.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "skills_manifest.json"


def to_ssh(repo: str) -> str:
    if repo.startswith("git@github.com:"):
        return repo
    prefix = "https://github.com/"
    if not repo.startswith(prefix):
        raise ValueError("only github.com repositories are supported")
    return "git@github.com:" + repo[len(prefix):]


def main() -> int:
    ap = argparse.ArgumentParser(description="Clone the seven external research skills.")
    ap.add_argument("--dest", default=str(ROOT / "skills"), help="destination directory")
    ap.add_argument("--ssh", action="store_true", help="use git@github.com URLs instead of HTTPS")
    ap.add_argument("--only", action="append", default=[], help="clone only these ids")
    args = ap.parse_args()

    dest = Path(args.dest).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    wanted = set(args.only)
    failures = []

    for skill in manifest["skills"]:
        sid = skill["id"]
        if wanted and sid not in wanted:
            continue
        target = dest / sid
        if target.exists():
            print(f"[skip] {sid}: {target} exists")
            continue
        repo = to_ssh(skill["repo"]) if args.ssh else skill["repo"]
        if not repo.endswith(".git"):
            repo += ".git"
        subdir = skill.get("subdir")
        if subdir:
            source = dest / "_sources" / sid
            source.parent.mkdir(parents=True, exist_ok=True)
            if not source.exists():
                print(f"[clone] {sid} -> {source}")
                r = subprocess.run(["git", "clone", "--depth", "1", repo, str(source)])
                if r.returncode != 0:
                    failures.append(sid)
                    continue
            src = source / subdir
            if not src.exists():
                print(f"[error] {sid}: subdir not found: {src}")
                failures.append(sid)
                continue
            print(f"[copy] {sid}: {src} -> {target}")
            shutil.copytree(src, target)
        else:
            print(f"[clone] {sid} -> {target}")
            r = subprocess.run(["git", "clone", "--depth", "1", repo, str(target)])
            if r.returncode != 0:
                failures.append(sid)

    print("\nDone. Entry points:")
    for skill in manifest["skills"]:
        if wanted and skill["id"] not in wanted:
            continue
        entry = dest / skill["id"] / skill.get("entry", "README.md")
        print(f"  {skill['id']:20s} {entry}")
    print("\nNotes:")
    print("- arxiv needs `pip install arxiv` (optional pymongo).")
    print("- PaperBanana / paper-orchestra need API keys and LaTeX; see their README.")
    print("- autoresearch needs a single NVIDIA GPU; do not run it in the paper repo.")
    print("- If HTTPS is blocked, rerun with --ssh.")
    if failures:
        print(f"\n[error] failed: {', '.join(failures)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
