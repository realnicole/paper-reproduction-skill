#!/usr/bin/env python3
"""Static audit of a paper repository for common reproduction pitfalls.

Read-only: it never modifies the repository. Output is meant to be saved as
repro/<slug>/01_repo_audit/auto_audit.md.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "venv", ".venv", "node_modules", "__pycache__", "site-packages", "datasets", "data", "results", "runs", ".idea", ".vscode"}
TEXT_EXT = {".py", ".sh", ".md", ".yaml", ".yml", ".toml", ".cfg", ".txt"}


def iter_files(repo: Path):
    for p in repo.rglob("*"):
        if p.is_dir() or any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix.lower() in TEXT_EXT:
            yield p


def main() -> int:
    ap = argparse.ArgumentParser(description="Read-only audit of a paper repository.")
    ap.add_argument("repo", help="path to the cloned paper repository")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of markdown")
    ap.add_argument("--out", default="", help="write the report to this file as UTF-8 (recommended on Windows)")
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    if not repo.exists():
        raise SystemExit(f"repo not found: {repo}")
    if args.out:
        # Windows console redirection uses a legacy code page; write UTF-8 explicitly.
        sys.stdout = open(args.out, "w", encoding="utf-8")

    findings = []
    stats = {"py": 0, "torch_load": 0, "torch_save": 0, "next": 0, "files": 0}

    def add(level, path, line, msg):
        findings.append((level, str(path.relative_to(repo)), line, msg))

    for p in iter_files(repo):
        stats["files"] += 1
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        lines = text.splitlines()
        if p.suffix == ".py":
            stats["py"] += 1
        for i, line in enumerate(lines, 1):
            if re.search(r"\.next\s*\(", line):
                stats["next"] += 1
                add("WARN", p, i, "Python 2 iterator.next(); Python 3 uses next(it) / __next__.")
            if "torch.load(" in line:
                stats["torch_load"] += 1
                if "weights_only" not in line:
                    add("WARN", p, i, "torch.load without weights_only; torch>=2.6 defaults to True and may reject TorchScript/pickles.")
            if "torch.save(" in line:
                stats["torch_save"] += 1
            if re.search(r"np\.(float|int|bool)\b", line):
                add("WARN", p, i, "deprecated NumPy scalar alias; may fail on NumPy>=1.24.")
            if "pkg_resources" in line:
                add("WARN", p, i, "pkg_resources is deprecated; pin setuptools or replace.")
            if re.search(r"(?:[A-Za-z]:[\\/]|/home/|/mnt/|/data/)", line) and p.suffix in {".py", ".sh"}:
                add("WARN", p, i, "hard-coded absolute path; make it configurable or document it.")
            if re.search(r"train_test_split|random_state", line):
                add("INFO", p, i, "split/seed logic; check whether the split is fixed and whether seeds change it.")
            if "h5py" in line or "loadmat" in line:
                add("INFO", p, i, "data reader; verify .mat v5 vs v7.3 and key/orientation conventions.")
            if re.search(r"seed_worker|manual_seed|np\.random\.seed", line):
                add("INFO", p, i, "seed handling; confirm RNG before model init and data order.")

    readme = repo / "README.md"
    if not readme.exists():
        add("ERROR", repo, 0, "README.md missing; commands/data/weights are hard to verify.")
    reqs = [repo / n for n in ("requirements.txt", "environment.yml", "pyproject.toml", "setup.py")]
    if not any(x.exists() for x in reqs):
        add("WARN", repo, 0, "no requirements/environment file; versions must be reconstructed.")
    if stats["torch_load"] and not stats["torch_save"]:
        add("WARN", repo, 0, "torch.load found but no torch.save; the repo may not save a checkpoint for inference/maps.")

    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    findings.sort(key=lambda x: (order.get(x[0], 3), x[1], x[2]))
    if args.json:
        import json
        print(json.dumps({"repo": str(repo), "stats": stats,
                          "findings": [{"level": a, "file": b, "line": c, "message": d} for a, b, c, d in findings]},
                         ensure_ascii=False, indent=2))
        return 0

    print(f"# Auto audit: {repo.name}\n")
    print("## Summary\n")
    print(f"- files scanned: {stats['files']} (py: {stats['py']})")
    print(f"- torch.load: {stats['torch_load']}; torch.save: {stats['torch_save']}; `.next(`: {stats['next']}")
    print(f"- findings: {len(findings)}\n")
    print("## Findings\n")
    for level, file, line, msg in findings:
        loc = f"{file}:{line}" if line else file
        print(f"- **{level}** `{loc}` — {msg}")
    print("\n## Next steps\n")
    print("1. Do not patch yet; verify each finding against the environment and README.")
    print("2. Prefer a runtime shim for compatibility; if a work-copy patch is needed, record the diff.")
    print("3. Verify data keys/orientation/class counts against the paper before training.")
    print("4. Check the model-selection protocol (target-best vs source-val) before comparing numbers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
