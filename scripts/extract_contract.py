#!/usr/bin/env python3
"""Draft a reproduction contract by scanning a repo (read-only, no execution).

This is a heuristic scanner: it finds argparse/config signals and writes a
reviewable draft. It does not prove the values are used.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

SKIP = {".git", "venv", ".venv", "node_modules", "__pycache__", "datasets", "data", "results", "runs", ".idea", ".vscode"}


def iter_files(repo: Path):
    for p in repo.rglob("*"):
        if p.is_dir() or any(part in SKIP for part in p.parts):
            continue
        if p.suffix.lower() in {".py", ".yaml", ".yml", ".json"}:
            yield p


def main() -> int:
    ap = argparse.ArgumentParser(description="Draft repro contract from a repo (read-only).")
    ap.add_argument("repo")
    ap.add_argument("--out", default="00_meta/contract.draft.json")
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    files = list(iter_files(repo))

    args_found = []
    signals = {k: [] for k in ["optimizer", "scheduler", "loss", "seed", "batch", "epochs", "lr", "weight_decay", "metrics", "model_selection", "data_paths"]}
    arg_re = re.compile(r"add_argument\(\s*['\"](--[A-Za-z0-9_-]+)['\"]([^\)]*)\)", re.S)
    default_re = re.compile(r"default\s*=\s*([^,\)]+)")
    type_re = re.compile(r"type\s*=\s*([^,\)]+)")

    for p in files:
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for m in arg_re.finditer(text):
            name, rest = m.group(1), m.group(2)
            dm = default_re.search(rest)
            tm = type_re.search(rest)
            args_found.append({
                "name": name,
                "default": dm.group(1).strip() if dm else None,
                "type": tm.group(1).strip() if tm else None,
                "file": str(p.relative_to(repo)),
            })
        checks = {
            "optimizer": r"torch\.optim\.(\w+)|optim\.(\w+)",
            "scheduler": r"(StepLR|CosineAnnealingLR|MultiStepLR|OneCycleLR|ReduceLROnPlateau|scheduler|warmup)",
            "loss": r"(CrossEntropyLoss|NLLLoss|MSELoss|SupCon|loss_fn|criterion|nll_loss)",
            "seed": r"(--seed|manual_seed|random_state)",
            "batch": r"(batch_size|--batch)",
            "epochs": r"(num_epoch|epochs|max_epoch)",
            "lr": r"(--lr|learning_rate|base_lr)",
            "weight_decay": r"(weight_decay|l2_decay)",
            "metrics": r"(OA|AA|Kappa|accuracy|f1|metrics)",
            "model_selection": r"(best_acc|best_|teacc|val_acc|save|state_dict)",
            "data_paths": r"(data_path|data_root|datasets/|loadmat|h5py)",
        }
        for key, pat in checks.items():
            for m in re.finditer(pat, text, re.I):
                line = text[:m.start()].count("\n") + 1
                signals[key].append(f"{p.relative_to(repo)}:{line}")

    commit = None
    try:
        commit = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        pass

    draft = {
        "repo": str(repo),
        "commit": commit,
        "files_scanned": len(files),
        "argparse": args_found,
        "signals": {k: sorted(set(v))[:20] for k, v in signals.items()},
        "_warning": "HEURISTIC DRAFT: values are not proven to be used; verify manually. Do not treat this as a contract.",
        "todo": [
            "verify data/version/split/hash against the paper",
            "verify metric definitions and ignored labels",
            "verify model selection and test-time protocol",
            "fill repro_contract.json manually; do not trust the draft",
        ],
    }
    out = Path(args.out)
    if not out.is_absolute():
        out = repo / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(draft, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] wrote {out}; args={len(args_found)} files={len(files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
