#!/usr/bin/env python3
"""Create a classified, expert-level reproduction workspace from templates."""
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
    "00_meta", "01_repo_audit", "02_env", "03_data", "04_logs",
    "05_metrics", "06_results", "07_code_guide", "08_review",
    "09_innovation", "10_report", "11_site", "12_ppt",
]

MAP = {
    "00_meta/input_intake.md": "input_intake.md",
    "00_meta/success_criteria.md": "success_criteria.md",
    "00_meta/repro_contract.json": "repro_contract.json",
    "01_repo_audit/repo_audit.md": "repo_audit.md",
    "01_repo_audit/claim_map.md": "claim_map.md",
    "01_repo_audit/code_paper_reconciliation.md": "code_paper_reconciliation.md",
    "01_repo_audit/tensor_trace.md": "tensor_trace.md",
    "02_env/env.md": "env.md",
    "03_data/data.md": "data.md",
    "03_data/metric_audit.md": "metric_audit.md",
    "03_data/data_leakage.md": "data_leakage.md",
    "03_data/baseline_alignment.md": "baseline_alignment.md",
    "04_logs/run_log.md": "run_log.md",
    "04_logs/change_log.md": "change_log.md",
    "04_logs/run_manifest.json": "run_manifest.json",
    "04_logs/training_dynamics.md": "training_dynamics.md",
    "05_metrics/metrics.csv": "metrics_table.csv",
    "05_metrics/experiment_matrix.csv": "experiment_matrix.csv",
    "05_metrics/evidence_map.csv": "evidence_map.csv",
    "05_metrics/seed_metrics.csv": "seed_metrics.csv",
    "06_results/figure_plan.md": "figure_plan.md",
    "06_results/qualitative_rubric.md": "qualitative_rubric.md",
    "07_code_guide/code_guide.md": "code_guide.md",
    "08_review/review.md": "review.md",
    "08_review/critical_review.md": "critical_review.md",
    "08_review/difference_attribution.md": "difference_attribution.md",
    "09_innovation/innovation.md": "innovation.md",
    "10_report/results_report.md": "results_report.md",
    "10_report/repro_scorecard.md": "repro_scorecard.md",
    "11_site/site_entry.json": "site_entry.json",
    "12_ppt/ppt_outline.md": "ppt_outline.md",
    "12_ppt/ppt_layout_checklist.md": "ppt_layout_checklist.md",
    "repro_plan.md": "repro_plan.md",
    "final_checklist.md": "final_checklist.md",
}


def main() -> int:
    ap = argparse.ArgumentParser(description="Create an expert-level reproduction workspace.")
    ap.add_argument("--slug", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--repo", default="")
    ap.add_argument("--venue", default="")
    ap.add_argument("--mode", default="", help="A-F")
    ap.add_argument("--persona", default="", help="learner/researcher/reviewer/engineer")
    ap.add_argument("--time-budget", default="")
    ap.add_argument("--gpu", default="")
    ap.add_argument("--target-level", default="L2")
    ap.add_argument("--out", default=str(ROOT / "repro"))
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    paper = Path(args.out).resolve() / args.slug
    if paper.exists() and not args.force:
        print(f"[error] {paper} exists; use --force", file=sys.stderr)
        return 2
    paper.mkdir(parents=True, exist_ok=True)
    for d in DIRS:
        (paper / d).mkdir(parents=True, exist_ok=True)

    for rel, tpl in MAP.items():
        dst = paper / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        src = TEMPLATES / tpl
        if src.exists():
            shutil.copyfile(src, dst)
        else:
            dst.write_text(f"# {rel}\n", encoding="utf-8")

    (paper / "01_repo_audit" / "auto_audit.md").write_text("# Auto audit\n\nRun: python scripts/audit_repo.py <repo>\n", encoding="utf-8")
    (paper / "06_results" / "README.md").write_text(
        "# Results\n\nCurves, confusion matrices, maps, checkpoints; filenames include seed/date. Paper figures must be labeled '论文原图，仅参考'.\n",
        encoding="utf-8",
    )

    meta = {
        "slug": args.slug, "title": args.title, "repo": args.repo, "venue": args.venue,
        "mode": args.mode, "persona": args.persona, "time_budget": args.time_budget,
        "gpu": args.gpu, "target_level": args.target_level,
        "created": dt.date.today().isoformat(),
    }
    (paper / "00_meta" / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] workspace: {paper}")
    print("[next] fill 00_meta/input_intake.md + repro_contract.json + claim_map.md; then audit the repo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
