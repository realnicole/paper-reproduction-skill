#!/usr/bin/env python3
"""Create a classified reproduction workspace from the skill templates."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"

DIRS = [
    "00_meta", "01_repo_audit", "02_env", "03_data",
    "04_logs", "05_metrics", "06_results", "07_code_guide",
    "08_review", "09_innovation", "10_report", "11_site", "12_ppt",
]

TEMPLATE_MAP = {
    "01_repo_audit/repo_audit.md": "repo_audit.md",
    "02_env/env.md": "env.md",
    "03_data/data.md": "data.md",
    "04_logs/run_log.md": "run_log.md",
    "04_logs/change_log.md": "change_log.md",
    "05_metrics/metrics.csv": "metrics_table.csv",
    "07_code_guide/code_guide.md": "code_guide.md",
    "08_review/review.md": "review.md",
    "09_innovation/innovation.md": "innovation.md",
    "10_report/results_report.md": "results_report.md",
    "11_site/site_entry.json": "site_entry.json",
    "12_ppt/ppt_outline.md": "ppt_outline.md",
    "repro_plan.md": "repro_plan.md",
    "final_checklist.md": "final_checklist.md",
}


def main() -> int:
    ap = argparse.ArgumentParser(description="Create a paper reproduction workspace.")
    ap.add_argument("--slug", required=True, help="short paper slug, e.g. ldgnet")
    ap.add_argument("--title", default="", help="paper title")
    ap.add_argument("--repo", default="", help="paper repository or paper URL")
    ap.add_argument("--venue", default="", help="venue / year")
    ap.add_argument("--time-budget", default="", help="2-4h / 1-3d / 1-2w")
    ap.add_argument("--depth", default="", help="inference / full-training / full-comparison")
    ap.add_argument("--out", default=str(ROOT / "repro"), help="output root")
    ap.add_argument("--force", action="store_true", help="overwrite an existing workspace")
    args = ap.parse_args()

    out_root = Path(args.out).resolve()
    paper = out_root / args.slug
    if paper.exists() and not args.force:
        print(f"[error] {paper} already exists; use --force to overwrite", file=sys.stderr)
        return 2
    paper.mkdir(parents=True, exist_ok=True)
    for d in DIRS:
        (paper / d).mkdir(parents=True, exist_ok=True)

    for rel, tpl in TEMPLATE_MAP.items():
        dst = paper / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        src = TEMPLATES / tpl
        if src.exists():
            shutil.copyfile(src, dst)
        else:
            dst.write_text(f"# {rel}\n", encoding="utf-8")

    (paper / "06_results" / "README.md").write_text(
        "# 结果图与 checkpoint\n\n把训练曲线、混淆矩阵、分类图、错误图、checkpoint 放在这里；文件名带 seed/日期。\n",
        encoding="utf-8",
    )

    meta = {
        "slug": args.slug,
        "title": args.title,
        "repo": args.repo,
        "venue": args.venue,
        "time_budget": args.time_budget,
        "depth": args.depth,
        "created": dt.date.today().isoformat(),
    }
    (paper / "00_meta" / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[ok] workspace: {paper}")
    print(f"[ok] meta:      {paper / '00_meta' / 'meta.json'}")
    print("[next] fill repro_plan.md, then audit the repo without modifying it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
