#!/usr/bin/env python3
"""Clone/verify the seven external research skills listed in skills_manifest.json.

Not vendored: this script clones into <dest>/<id>. For a skill with a subdir
(arxiv), it copies that subdir to <dest>/<id>. It verifies every manifest entry
and subskill path and warns (or fails with --strict) when something is missing.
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


def verify(dest: Path, manifest: dict, strict: bool) -> int:
    problems = []
    for skill in manifest["skills"]:
        sid = skill["id"]
        base = dest / sid
        if not base.exists():
            problems.append(f"{sid}: missing directory {base}")
            continue
        entry = base / skill.get("entry", "README.md")
        if not entry.exists():
            problems.append(f"{sid}: entry missing: {entry}")
        for sub in skill.get("subskills", []):
            p = base / sub
            if not p.exists():
                problems.append(f"{sid}: subskill missing: {p}")
    if problems:
        print("[warn] skill verification problems:")
        for x in problems:
            print("  -", x)
        if strict:
            return 1
    else:
        print("[ok] all manifest entries/subskills exist")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Clone and verify the seven external research skills.")
    ap.add_argument("--dest", default=str(ROOT / "skills"))
    ap.add_argument("--ssh", action="store_true")
    ap.add_argument("--only", action="append", default=[])
    ap.add_argument("--verify-only", action="store_true", help="do not clone; only verify existing paths")
    ap.add_argument("--strict", action="store_true", help="exit 1 on missing entries/subskills")
    args = ap.parse_args()

    dest = Path(args.dest).resolve()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if args.verify_only:
        return verify(dest, manifest, args.strict)

    dest.mkdir(parents=True, exist_ok=True)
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
                    shutil.rmtree(source, ignore_errors=True)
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
                shutil.rmtree(target, ignore_errors=True)
                failures.append(sid)

    print("\nEntry points:")
    for skill in manifest["skills"]:
        if wanted and skill["id"] not in wanted:
            continue
        print(f"  {skill['id']:20s} {dest / skill['id'] / skill.get('entry', 'README.md')}")
    print("\nNotes: arxiv needs `pip install arxiv`; PaperBanana/paper-orchestra need API keys/LaTeX; autoresearch needs a single GPU and must not run in the paper repo.")
    if failures:
        print(f"\n[error] clone failures: {', '.join(failures)}", file=sys.stderr)
        return 1
    return verify(dest, manifest, args.strict)


if __name__ == "__main__":
    raise SystemExit(main())
