# paper-reproduction-skill

An expert-level, claim-first workflow for reproducing deep learning papers. It is not a "clone, install, run" checklist: it builds a claim map, pre-registers success criteria, aligns data/metrics/protocol/baselines, audits the code down to shapes and implementation details, attributes differences with a factor tree, and produces an evidence package with a maturity scorecard.

> Repository: `https://github.com/<your-account>/paper-reproduction-skill`
> This is a reusable skill. The public `site/` starts empty: add your own sanitized entries; the worked example in `examples/worked-example/` is synthetic (format only).

**Language policy:** `SKILL.md`/README/templates/scripts are English for portability; the detailed methodology/code docs are Chinese; outputs follow the user's language.

## What makes it expert-level

| Layer | What it does |
|---|---|
| Claim-first | reproduces **claims** (C0 main, C1 supporting, C2 auxiliary, C3 incidental), not just a metric |
| L0–L4 maturity | environment → baseline → stability → claim-level → critical reproduction, with gates |
| Experiment design | factors/levels, controls, negative controls, sensitivity, interactions, statistical power |
| Baseline alignment | official implementation/weights/eval, data/split/metric/test-time/model-selection alignment |
| Reproducibility contract | env lock, data hash/split, seeds, commands, run manifest, clean-room rerun |
| Difference attribution | metric → data → protocol → implementation → hyperparameters → environment → paper ambiguity |
| Code thinking | skeleton, hidden implementation details, tensor/gradient/memory trace, training dynamics, code–paper reconciliation |
| Critical review | leakage, unfair baselines, test-time tuning, transductive selection, cherry-picked seeds, missing ablations, statistics, compute fairness |
| Generic by design | GitHub/arXiv/PDF inputs; code/no-code/partial-code; single/multi-GPU/CPU; learner/researcher/reviewer/engineer personas |
| Seven-skill fusion | literature, writing, plotting, diagrams, review, audit, new experiments — with handoffs and provenance |

Read the detail:

- [`docs/专家级复现方法论.md`](docs/专家级复现方法论.md) — L0–L4, claim map, experiment design, baseline alignment, contract, success criteria, attribution, critical review.
- [`docs/专家级代码思考.md`](docs/专家级代码思考.md) — code skeleton, hidden details, tensor/gradient/training dynamics, code–paper reconciliation, engineering, script contract.
- [`docs/融合映射.md`](docs/融合映射.md) — seven-skill handoffs, verification, provenance.
- [`docs/诊断报告.md`](docs/诊断报告.md) — why the previous version was shallow (maintainers).
- [`docs/高频复现模式.md`](docs/高频复现模式.md) — distilled symptoms/checks/fixes.
- [`docs/技能说明.md`](docs/技能说明.md) — triggers, inputs, outputs, phases.
- [`docs/复现检查清单.md`](docs/复现检查清单.md) — gates G0–G4.

## Input modes (ask first)

| Mode | Input | What is possible |
|---|---|---|
| A | code + official weights + data | L0–L4 |
| B | code, no weights/data | L0–L3; training/data acquisition |
| C | paper only (arXiv/PDF) | reimplementation plan; L0–L1 max without a run |
| D | partial code | infer/eval audit; training may be impossible |
| E | official + third-party code | oracle comparison; attribution |
| F | review-only | no run; claim/evidence/code audit |

Always ask: time budget, GPU, data/weights access, persona (learner/researcher/reviewer/engineer), target claims. Never assume a GitHub repo, one dataset, or one GPU.

## Maturity levels and gates

| Level | Meaning | Gate |
|---|---|---|
| L0 | env/data/model smoke | G0 + G1 |
| L1 | main metric within pre-registered tolerance | G2 |
| L2 | aligned protocol + multi-seed mean±std/CI | G2 |
| L3 | core claims + ablations/controls + same-protocol baseline + qualitative | G3 |
| L4 | attribution + robustness/boundary + negative results + critique | G4 |

**Metric match ≠ claim reproduced.** Report metric status and claim status separately; a failed/partial/negative reproduction is a valid output.

## Workflow

```text
P0 Intake/contract + claim map
P1 Literature positioning (arxiv + Supervisor deep-research)
P2 Experiment design (factors/controls/sensitivity/statistics)
P3 Code audit + code thinking (shape/gradient/dynamics/reconciliation)
P4 Baseline alignment + data/metric/leakage audit
P5 Baseline run + multi-seed evidence + run manifest
P6 Comparisons/ablations/sensitivity (if depth; same-protocol baselines)
P7 Difference attribution + critical review
P8 Report/code guide/scorecard/site/PPT
P9 Clean-room rerun + archive + final scorecard
```

Each phase has a gate; do not advance on a failed gate. Stop and write a partial report when data is unavailable, the claim is untestable, the code is broken beyond a shim, or the budget is exhausted.

## Seven-skill stack

The skill **orchestrates** seven public research skills; it does not vendor them. Install:

```bash
python scripts/setup_skills.py --dest ./skills
# if GitHub HTTPS is blocked:
python scripts/setup_skills.py --dest ./skills --ssh
```

| Stage | Skill | Handoff | Verification |
|---|---|---|---|
| Literature | arxiv + Supervisor deep-research | related_work with IDs | citations verified; abstract ≠ full text |
| Claim/design | Supervisor tech-paper-template + idea-evaluator | claim map/pre-mortem | C0 has experiment/metric/tolerance |
| Code audit | AI-research-SKILLs ARA compiler | audit artifact/code map | no execution; internal consistency |
| Plots | figures4papers + academic-plotting | plot scripts/PNG/PDF | numbers from metrics/logs |
| Diagrams | PaperBanana + Supervisor figure-designer | PNG drafts | labels/arrows human-checked |
| Writing | Supervisor paper-writer + paper-orchestra | report/LaTeX | citations/numbers verified |
| Review | Supervisor pre-submission-reviewer + AI rigor-reviewer | CRITICAL/MAJOR/MINOR | simulated review only |
| New experiments | autoresearch | results.tsv | isolated branch/GPU; not reproduction |

Full mapping and provenance: [`docs/融合映射.md`](docs/融合映射.md). External skills produce drafts/suggestions, not evidence.

## Output layout

```text
repro/<slug>/
  00_meta/            intake.md, repro_contract.json, meta.json
  01_repo_audit/      repo_audit.md, auto_audit.md, claim_map.md,
                      code_paper_reconciliation.md, tensor_trace.md
  02_env/             env.md
  03_data/            data.md, metric_audit.md, data_leakage.md, baseline_alignment.md
  04_logs/            run_log.md, change_log.md, run_manifest.json, training_dynamics.md
  05_metrics/         metrics.csv, experiment_matrix.csv, evidence_map.csv
  06_results/         figures, maps, checkpoints, figure_plan.md, qualitative_rubric.md
  07_code_guide/      code_guide.md
  08_review/          review.md, critical_review.md, difference_attribution.md
  09_innovation/      innovation.md
  10_report/          results_report.md, repro_scorecard.md
  11_site/            site_entry.json
  12_ppt/             ppt_outline.md
```

Every metric/claim in `metrics.csv`/`evidence_map.csv` needs a source. Run:

```bash
python scripts/freeze_criteria.py repro/<slug>      # pre-registration
python scripts/check_contract.py repro/<slug>       # level-aware
python scripts/check_evidence.py repro/<slug> --strict
python scripts/stats.py 05_metrics/seed_metrics.csv --compare ours baseline  # matched seeds only
python scripts/trace_shapes.py --demo                # smoke the tracer
python scripts/audit_repo.py <repo> --out 01_repo_audit/auto_audit.md  # UTF-8 on Windows
python scripts/check_pptx.py <deck>.pptx --strict --min-picture-area 0.5 --picture-pages 7-13
```


## HTML knowledge base

The public `site/` starts **empty**: no unpublished reproduction conclusions or figures. Open [`site/index.html`](site/index.html) locally (no server), add sanitized entries, then rebuild:

```bash
python scripts/build_site.py
# or append an entry:
python scripts/add_paper.py --entry <entry.json>
```

Schema: `templates/site_entry.json`; a synthetic format example: `site/papers.example.json`. The worked example in `examples/worked-example/` is **synthetic** (format only, not a real paper/reproduction). Paper numbers and reproduction numbers must stay separate; no unrun results.

Tests: `python -m unittest discover -s tests`

## Install / trigger

```bash
cp -r <path-to-repo> ~/.claude/skills/paper-reproduction
```

Or reference `SKILL.md` directly. Triggers:

- “复现这篇论文：<GitHub/arXiv/PDF>”
- “审一下这篇论文的代码和 claim”
- “复现，我有 3 天 / 1 周；GPU 是 …；数据在 …”
- “先问我时间/GPU/数据，再开始”

The first action is intake; if the paper has no code or weights, say so and downgrade the mode instead of faking a run.

## What changed vs the earlier version

- Added claim map, experiment matrix, pre-registered success criteria, baseline alignment, repro contract, run manifest, metric/data-leakage audits, attribution tree, scorecard, and clean-room rerun.
- Added expert code thinking: skeleton, hidden implementation details, tensor/gradient/memory trace, training dynamics, code–paper reconciliation, engineering/numerics, script contract.
- Made the skill generic: six input modes, four personas, no local paths/dataset/GPU assumptions; arXiv/PDF-only and review-only are first-class.
- Upgraded the seven-skill integration from a table to handoffs, verification, and provenance.
- Kept C1–C7 as an output/constraint compatibility layer; the main line is L0–L4 + claim/evidence/attribution.

## Privacy / sanitization

No local absolute paths, usernames, lab names, server addresses, personal screenshots, API keys, or private dataset paths. Use `<workspace>`, `<skills-dir>`, `<paper-materials>`, `<repo-url>`. The public site is empty by default; add sanitized entries only. Do not publish unpublished conclusions, private data, or personal screenshots. Paper figures are marked “论文原图，仅参考”.

## License

MIT for this repo’s docs/templates/scripts. The seven external skills have their own licenses (e.g., Supervisor CC BY-NC-SA 4.0, figures4papers CC BY-NC 4.0, PaperBanana/paper-orchestra Apache-2.0); check before commercial use.
