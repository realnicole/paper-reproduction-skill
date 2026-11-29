---
name: paper-reproduction
license: MIT
metadata:
  version: "2.1.0"
  inputs: [paper, repo, arXiv, PDF, time, GPU, data, weights, persona]
  outputs: [claim map, contract, logs, metrics, scorecard, report, code guide, site entry]
description: Expert-level reproduction of deep learning papers from a GitHub/arXiv/PDF link. Use when the user asks to reproduce, audit, or review a paper's code and claims. It asks for time/GPU/data/persona first, builds a claim map and pre-registered success criteria, audits the repo without modifying core code, aligns data/metrics/protocol/baselines, runs multi-seed evidence, attributes differences with a factor tree, produces a claim-level scorecard/report/code guide, updates a static knowledge site, and asks about a group-meeting deck. It integrates seven external research skills with explicit handoffs and provenance.
---

# Paper Reproduction Skill (Expert Edition)

A research-grade workflow for reproducing deep learning papers. The unit of reproduction is **a claim**, not a metric; the output is **a defensible evidence package**, not a runnable script.

Read first (the depth behind this file):

- `docs/专家级复现方法论.md` — L0–L4, claim map, experiment design, baseline alignment, contract, success criteria, attribution, critical review.
- `docs/专家级代码思考.md` — code skeleton, hidden implementation details, tensor/gradient/training dynamics, code–paper reconciliation, engineering, script contract.
- `docs/融合映射.md` — seven-skill handoffs, verification, provenance.
- `docs/高频复现模式.md` — distilled symptoms/checks/fixes.
- `docs/诊断报告.md` — why the previous version was shallow (for maintainers).

## Language policy

- `SKILL.md`, `README.md`, templates, scripts: English for portability.
- Detailed methodology/code docs: Chinese (the working language).
- Reports/outputs follow the user's language.

## 0. Who this is for, and what it is not

Personas (ask which one; output adapts):

| Persona | Primary output |
|---|---|
| learner / student | guided reading, code map, reproduction report, teaching notes |
| researcher / author | claim map, experiment matrix, attribution, reproducibility contract |
| reviewer | claim-evidence audit, leakage/fairness/statistics review, scorecard |
| engineer | baseline alignment, script contract, run manifest, clean-room rerun |

Input modes (ask; do not assume a GitHub repo):

| Mode | Input | What is possible |
|---|---|---|
| A | code + official weights + data | L0–L4 |
| B | code, no weights/data | L0–L3; training/data acquisition needed |
| C | paper only (arXiv/PDF) | paper-level reimplementation plan; L0–L1 max without a run |
| D | partial code | infer/eval audit; training reproduction may be impossible |
| E | official + third-party code | oracle comparison; attribution |
| F | review-only | no run; claim/evidence/code audit |

**Not** for a pure literature summary without code/data (use the literature skill). **Never** claim a paper is reproduced because one metric matches.

## 1. Hard red lines (C5)

1. **Do not modify the paper's core code** — model architecture, loss, training loop, or data-processing logic. Allowed: input/hyperparameter changes for comparisons; recording/instrumentation in a **work copy** (checkpoint saving, logging) with a diff.
2. **Ask before irreversible or uncertain actions** — deleting repos, overwriting weights, force-pushing, installing system packages on shared machines, patching a code bug, downloading restricted data.
3. **Every conclusion needs evidence** — command, log line, metric file, checkpoint, figure. Never invent numbers, curves, citations, or "probably works". Mark unrun/unverified explicitly.
4. **No defensive language** — state what failed, what was checked, what is missing. Do not blame the user, environment, or paper to hide a failure.
5. **Critically question the result** — leakage, wrong split, transductive model selection, metric mismatch, unfair baselines, cherry-picked seeds.
6. **Propose better approaches** — explain the reason; let the user decide; do not silently change the scope.
7. **Respect licenses/privacy** — record repo/data/model licenses; do not upload non-redistributable data/weights; no API keys/private data.
8. **Sanitize public artifacts** — no local absolute paths, usernames, lab names, server addresses, personal screenshots, or private dataset paths. Use `<workspace>`, `<skills-dir>`, `<paper-materials>`, `<repo-url>`.

## 2. Intake (ask first; never assume)

Use `AskUserQuestion` if available; otherwise ask in chat. Ask at most 4 at a time:

1. **Time budget** (2–4h / 1–3d / 1–2w) → target level.
2. **Compute** (GPU model/memory, CPU-only, shared/cluster, no GPU).
3. **Data/weights access** (official data? official weights? license? local path?).
4. **Persona/depth** (learner / researcher / reviewer / engineer; which claims matter).
5. **Input mode** (A–F above).
6. **Target claims** (C0 main; optional C1).

Record in `00_meta/intake.md` and `00_meta/repro_contract.json`. If the user does not know, propose defaults and mark them as assumptions.

Time → level (upper bound, not a promise):

| Budget | Target | Must not claim |
|---|---|---|
| 2–4h | L0–L1 (inference/smoke; official weights only) | full training or claim-level |
| 1–3d | L1–L2 (baseline, multi-seed if possible) | full ablation/critical |
| 1–2w | L3–L4 (claims, controls, attribution, critique) | “fully reproduced” without gates |

If paper-only or no weights: explicitly say inference/full reproduction is impossible; deliver a reimplementation/audit plan, not a fake run.

## 3. Maturity levels and gates (never skip)

| Level | Meaning | Gate |
|---|---|---|
| L0 | environment/data/model smoke | G0 + G1 |
| L1 | main metric within pre-registered tolerance (single run) | G2 |
| L2 | stable: aligned protocol + multi-seed + mean±std/CI | G2 |
| L3 | claim-level: core claims + ablations/controls + same-protocol baseline + qualitative | G3 |
| L4 | critical: difference attribution + robustness/boundary + negative results + critique | G4 |

- **G0 Contract**: input mode, claim map, metric definitions, protocol, tolerance, data/weights access, budget.
- **G1 Alignment**: data/split/metric/test-time/model-selection aligned; official oracle identified; one-batch smoke.
- **G2 Baseline**: main metric in tolerance; logs/run manifest; multi-seed per depth.
- **G3 Claims**: C0/C1 have evidence; key ablations/controls; baseline under same protocol; qualitative.
- **G4 Critique**: factor-tree attribution; leakage/fairness/statistics; falsification; scorecard; unrun list.

If a gate fails, write a **partial report**; do not upgrade the level.

**Core rule: metric match ≠ claim reproduced.** Report `metric_status` and `claim_status` separately.

## 4. Phase 0 — Contract and claim map

> **Freeze the criteria.** After filling `00_meta/success_criteria.md`, run `python scripts/freeze_criteria.py repro/<slug>`. The contract stores a hash; later changes require `--amend --reason`. A pre-registration without a freeze is only a slogan.

Outputs: `00_meta/intake.md`, `claim_map.md`, `experiment_matrix.csv`, `success_criteria.md`, `repro_contract.json`.

1. Read abstract/intro/conclusion/tables; extract claims:
   - C0 main (1–2), C1 supporting (modules/loss/data), C2 auxiliary (efficiency/robustness/qualitative), C3 incidental.
   - For each: paper evidence (table/figure/section), operationalization (experiment/metric), tolerance, code location, status, falsifier.
2. Pre-register success criteria **before** running:
   - numeric tolerance (paper std/CI or practical threshold; state why);
   - direction/effect size; per-class/qualitative rubric; stability.
3. Define experiment matrix: factors/levels/controls/confounds/cost/priority (diagnostic vs claim).
4. Fill `repro_contract.json` (see `templates/repro_contract.json`):
   paper/repo/commit/license; env; data/hash/split; seeds; commands; metrics; model selection; expected/tolerance; evidence.
5. Use the seven skills here:
   - `arxiv` + `supervisor/skills/deep-research/SKILL.md`: literature/context (`related_work.md`, provenance tags).
   - `supervisor/skills/tech-paper-template/SKILL.md` + `supervisor/skills/idea-evaluator/SKILL.md`: claim/experiment pre-mortem.
   - `ai-research-skills/21-research-ideation`: only if the user asks for new ideas, not as evidence.

Gate G0: every C0 has an operational experiment, metric, tolerance, and code location (or "not implemented").

## 5. Phase 1 — Literature positioning (optional, evidence-aware)

Use `arxiv` search/get and `supervisor/skills/deep-research/SKILL.md`:

- establish task/benchmark/related work; verify arXiv version and paper tables;
- record citations with DOI/arXiv ID; never invent BibTeX;
- output `related_work.md` with `source_skill: arxiv; supervisor/skills/deep-research/SKILL.md`.

Do not let literature skills replace experiments; abstracts are not full-text evidence.

## 6. Phase 2 — Paper anatomy and experiment design

1. Claim map (Phase 0) → design the **minimum experiments that can support/refute each C0/C1**.
2. Experiment design:
   - factors/levels (data/split/preprocess/backbone/pretrained/loss/LR/batch/aug/model-selection/test-time/seed);
   - controls and negative controls (random labels, shuffled data, no module, chance);
   - diagnostic vs claim experiments; one-factor-at-a-time for diagnosis; factorial for interactions if budget;
   - sensitivity ranges; no test-set tuning; pre-register.
3. Baseline plan: proposed + 1–2 key baselines under the same data/split/eval/budget; if impossible, state it.
4. Statistics: 3–5 seeds; mean±std/CI; paired tests/effect size; variance decomposition (seed vs split).
5. Use 420 checklist (setup/parameter/quantitative/qualitative/ablation/auxiliary/complexity/time); mark must/optional/not-run.
6. Use `supervisor/skills/idea-evaluator/SKILL.md` to pre-mortem the plan; it may suggest cuts, not change the paper.

Gate G0 → G1.

## 7. Phase 3 — Code audit and code thinking (no core edits)

1. Clone the repo (SSH fallback if HTTPS blocked); record URL/commit/license; hash core files.
2. Run read-only audits:
   ```bash
   python scripts/audit_repo.py <repo> --out 01_repo_audit/auto_audit.md
   python scripts/extract_contract.py <repo> --out 00_meta/contract.draft.json
   ```
3. Build the code map (see `docs/专家级代码思考.md`):
   - entry/config → data → model → loss → train/infer → metric;
   - key implementation details: normalization, loss weights/reduction, sampling/augmentation, label mapping/ignored labels, model selection, test-time, post-processing, initialization/pretrained/frozen, EMA/AMP/schedule.
4. Code–paper reconciliation (`templates/code_paper_reconciliation.md`):
   - each formula/claim → file:line → variable/shape → discrepancy → impact → evidence.
5. Tensor/gradient/memory trace (`templates/tensor_trace.md`): shapes, grad norms, memory; runtime hooks, not core edits.
6. Training dynamics (`templates/training_dynamics.md`): LR/warmup/clip/EMA/AMP/batch/schedule; loss/grad curves; overfit test.
7. Engineering: AMP/TF32/distributed/accumulation/numerics; note what changes numbers.
8. If a code bug is certain: report file:line + error; propose runtime shim or minimal work copy; ask before editing; record diff.

Use `ai-research-skills/22-agent-native-research-artifact/compiler/SKILL.md` to create an auditable `ara/` artifact if the user wants provenance; it does not execute code.

Shape/gradient self-check:

```bash
python scripts/trace_shapes.py --module <model.py> --factory build_model --factory-args '{"num_classes": 7}' --shape 1,102,13,13 --grad --out 01_repo_audit/tensor_trace.generated.md
```

This imports/runs the user's model; use a disposable/work tree and do not edit the paper's core code.

Gate G1: data/metric/protocol alignment plan, code map, reconciliation table, smoke test.

## 8. Phase 4 — Baseline alignment and metric/data audit

1. Official oracle:
   - if official weights/eval exist, run them first; recompute the paper metric; store as oracle;
   - if not, use the paper's eval code as the reference; document missing pieces.
2. Align:
   - data version/hash/split/preprocess/augmentation/label mapping/ignored labels;
   - metric implementation (macro/micro, class mapping, threshold, post-processing);
   - protocol (train/val/test, model selection, early stop, test-time/TTA, transductive/target labels);
   - budget (backbone/pretrained/batch/epochs/LR/aug/compute);
   - numerics (GPU/CUDA/AMP/TF32/cudnn/distributed/batch).
3. Metric audit (`templates/metric_audit.md`): independently recompute OA/AA/Kappa/F1 from saved pred/label; compare with the code's metric.
4. Data leakage audit (`templates/data_leakage.md`): overlap, duplicates, same-scene, preprocessing, target-label selection.
5. Fill `repro_contract.json`; run `python scripts/check_contract.py <repro-dir>`.
6. Baseline alignment table (`templates/baseline_alignment.md`): paper/default/ours; match/mismatch/impact.

Gate G1 → G2.

## 9. Phase 5 — Baseline run and evidence

1. Run the documented recipe **and** the paper's best setting if different; record commands/config/seed/hardware.
2. Save `run_manifest.json` per run (`templates/run_manifest.json`): cmd, commit, config hash, seed, env, GPU, start/end, runtime, peak memory, log, metrics, figures, checkpoint.
3. Save logs, metrics, qualitative maps; do not save only the best epoch.
4. Multi-seed if depth ≥ L2; report mean±std/CI, all seeds, not the best.
5. Report `metric_status` vs `claim_status`:
   - metric in tolerance but protocol/model selection differs → not a claim reproduction.
   - metric out of tolerance → Phase 7, not "paper is wrong".

Gate G2.

## 10. Phase 6 — Comparisons, ablations, sensitivity (depth)

1. Only change input/hyperparameters; one variable at a time for diagnosis; factorial for interactions if budget.
2. Same-protocol baseline: rerun key baselines; if impossible, state the limitation.
3. Controls: random labels/shuffled data/no module/no augmentation/chance; rule out trivial explanations.
4. Sensitivity: LR/λ/α/batch/patch/epochs; ranges/curves; no test-set tuning.
5. Every comparison: what changed, why, hypothesis, what stayed fixed, result, support/refute, cost.
6. Ablations that change model/loss require explicit user approval and a diff; otherwise mark "not run".
7. Use `templates/experiment_matrix.csv`; fill actual results.

Gate G3: C0/C1 evidence + controls + same-protocol baseline (or explicit limitation).

## 11. Phase 7 — Difference attribution and critical review

Before attribution, write multi-seed rows to `05_metrics/seed_metrics.csv` and run:

```bash
python scripts/stats.py 05_metrics/seed_metrics.csv --compare ours baseline --out 05_metrics/stats.md
# paired tests require identical seed sets; use --allow-partial-pairs only for a pre-specified subset
```

1. Attribution tree (`templates/difference_attribution.md`):
   metric → data → protocol → implementation → hyperparameters → environment → paper ambiguity.
   For each branch: symptom, diagnostic experiment, evidence, supported/refuted/unknown, confidence.
2. Recompute metric; replay official split; switch model selection; revert one implementation detail; one-factor hyperparameter; toggle AMP/determinism; compare checkpoints.
3. Critical review (`templates/critical_review.md`):
   leakage, unfair baselines, test-time tuning, transductive selection, cherry-picked seeds, missing ablations, statistical significance, compute fairness, hidden assumptions, generalization, ethics.
4. Falsification: what result would change the claim; what is the weakest link; what remains unknown.
5. Use:
   - `supervisor/skills/pre-submission-reviewer/SKILL.md` for reviewer-style CRITICAL/MAJOR/MINOR;
   - `ai-research-skills/22-agent-native-research-artifact/rigor-reviewer/SKILL.md` for claim-evidence consistency;
   - do not treat either as real peer review.

Gate G4.

## 12. Phase 8 — Outputs (C1–C7 compatibility)

Required outputs (templates in `templates/`):

- `10_report/results_report.md`: paper/claim map, environment, method, protocol alignment, results (paper vs ours), multi-seed, qualitative, comparisons, attribution, critique, limitations, unrun list.
- `07_code_guide/code_guide.md`: code map, implementation details, tensor/training dynamics, code–paper reconciliation, breakpoints.
- `10_report/repro_scorecard.md`: L0–L4, gates, metric/claim status, confidence.
- `05_metrics/metrics.csv` + `evidence_map.csv`: each metric/claim has a source.
- `08_review/review.md` + `critical_review.md`; `09_innovation/innovation.md`.
- `11_site/site_entry.json`; update `site/papers.json`, rebuild `site/index.html`.
- If a PPT is requested: use `templates/ppt_outline.md`; real figures only; result pages use a conclusion sentence + 2–3 bullets, with the figure at ≥50% of slide area.
- Run presentation QA before delivery:

```bash
python scripts/check_pptx.py <deck>.pptx --strict --min-picture-area 0.5 --picture-pages 7-13
```

Fix any picture-over-text/table overlap, off-slide shape, speaker notes, local path, AI phrase, or result page below the picture-area target. Use `templates/ppt_layout_checklist.md` for the manual visual pass.

Output quality rules:
- separate **paper numbers**, **our numbers**, **our speculation**;
- every number has a source; unrun = “未运行”;
- no “best run” presented as mean;
- paper figures labeled “论文原图，仅参考”;
- no speaker notes or source/path footers in the final deck unless explicitly requested.

## 13. Phase 9 — Clean-room, archive, scorecard

1. Clean-room rerun: new env/another machine using contract + lockfile + data hash; at least smoke + one seed. **Acceptance:** same contract/data hash/lockfile; smoke passes; main metric within pre-registered tolerance; else write "clean-room not verified".
2. Archive: logs, contract, manifest, metrics, figures, checkpoints (if allowed), diff, environment lock.
3. Scorecard: L0–L4, gate pass/fail, metric/claim status, confidence, what was not done.
4. If the claim is refuted/partial: write a negative/partial report; do not hide it.
5. Update the site with `repro_level`, claims, scorecard, limitations; keep paper vs ours separate. The public site starts **empty**; do not commit unpublished reproduction conclusions or figures. Add entries only after sanitization/review.
6. Ask about PPT; if yes, generate from real figures only.

## 14. Seven-skill pipeline (handoff + provenance)

Install once:

```bash
python scripts/setup_skills.py --dest ./skills
# if HTTPS is blocked: --ssh
```

| Stage | Skill | Handoff | Verification |
|---|---|---|---|
| Literature | `arxiv` + `supervisor/skills/deep-research/SKILL.md` | `related_work.md` with IDs/versions | citations verified; abstract ≠ full text |
| Claim/design | `supervisor/skills/tech-paper-template/SKILL.md` + `idea-evaluator` | `claim_map.md`, pre-mortem | C0 has experiment/metric/tolerance |
| Code audit | `ai-research-skills/22-agent-native-research-artifact/compiler/SKILL.md` | `ara/`/code map | no execution; internal consistency only |
| Plots | `figures4papers` + `ai-research-skills/academic-plotting` | plot scripts/PNG/PDF | numbers from metrics/logs |
| Diagrams | `paperbanana` + `supervisor/skills/figure-designer/SKILL.md` | PNG drafts | labels/arrows human-checked; binary only |
| Writing | `supervisor/skills/paper-writer/SKILL.md` + `paper-orchestra` | report/LaTeX | citations/numbers verified; no fabricated BibTeX |
| Review | `supervisor/skills/pre-submission-reviewer/SKILL.md` + `ai-research-skills/22-agent-native-research-artifact/rigor-reviewer/SKILL.md` | CRITICAL/MAJOR/MINOR; six-dim audit | simulated review only |
| New experiments | `autoresearch` | `results.tsv` | isolated branch/container/GPU; never in paper repo; not reproduction |

Full mapping, reject conditions, and provenance: `docs/融合映射.md`. Every output/template should carry `source_skill` for fused capabilities.

## 15. Templates and scripts

`scripts/freeze_criteria.py`, `scripts/stats.py`, `scripts/trace_shapes.py` are part of the executable layer; templates alone are not enough.

- `templates/`: `repro_plan.md`, `input_intake.md`, `claim_map.md`, `experiment_matrix.csv`, `success_criteria.md`, `repro_contract.json`, `baseline_alignment.md`, `metric_audit.md`, `data_leakage.md`, `code_paper_reconciliation.md`, `tensor_trace.md`, `training_dynamics.md`, `run_manifest.json`, `evidence_map.csv`, `difference_attribution.md`, `critical_review.md`, `repro_scorecard.md`, `results_report.md`, `code_guide.md`, `review.md`, `innovation.md`, `figure_plan.md`, `qualitative_rubric.md`, `site_entry.json`, `ppt_outline.md`, `ppt_layout_checklist.md`, `run_log.md`, `change_log.md`.
- `scripts/`: `init_repro.py`, `audit_repo.py`, `extract_contract.py`, `check_contract.py`, `check_evidence.py`, `stats.py`, `trace_shapes.py`, `freeze_criteria.py`, `check_pptx.py`, `build_site.py`, `add_paper.py`, `setup_skills.py`.

## 16. Stop/ask rules

Stop and write a partial report when:
- data/weights are unavailable and cannot be legally obtained;
- the claim is not operationalizable (no metric/experiment can test it);
- the code is broken beyond a documented shim/work copy;
- the budget is exhausted;
- the result contradicts the claim and cannot be attributed with available evidence.

Ask before:
- deleting/overwriting/force-pushing/overwriting weights;
- editing any core code (model/loss/train/data);
- long shared-GPU jobs;
- downloading/uploading restricted data;
- publishing artifacts with personal or unpublished information.

## 17. Generic and privacy

- No assumption of one user, one repo, one dataset, one GPU, one OS, one Python.
- Input can be GitHub/arXiv/PDF; modes A–F; adapt output.
- Use placeholders; no local paths/accounts/lab names/server IPs/WeChat filenames.
- Case studies in `site/` are public-paper examples; a user may delete/replace them.
- If artifacts are public, sanitize; if not, keep local.

## 18. Acceptance checklist

- [ ] Intake recorded: persona, mode, time, GPU, data/weights access.
- [ ] Claim map: C0/C1 with paper evidence, experiment, metric, tolerance, code location, falsifier.
- [ ] Experiment matrix and success criteria pre-registered.
- [ ] Code map + implementation-detail audit + code–paper reconciliation.
- [ ] Baseline alignment: data/metric/protocol/test-time/model selection/official oracle.
- [ ] `repro_contract.json` + `run_manifest.json` complete.
- [ ] Baseline result with logs, metrics, qualitative figure; multi-seed per depth.
- [ ] Claim/ablation/control evidence; same-protocol baseline or explicit limitation.
- [ ] Difference attribution tree with evidence/confidence; critical review (leakage/fairness/statistics).
- [ ] Scorecard L0–L4; metric/claim status; unrun list.
- [ ] Report/code guide separate paper vs ours vs speculation; every number sourced.
- [ ] Site updated; PPT asked; public artifacts sanitized.
- [ ] No core code modified; all work-copy/instrumentation diffs recorded.

## 19. C1–C7 compatibility (legacy requirements)

The original C1–C7 remain satisfiable as a subset: C1 intake/budget; C2 paper/module/qualitative figure; C3 innovation/limitation/idea (419/423/424 + review skills); C4 site; C5 red lines; C6 artifact classification; C7 PPT ask. The expert layers (claim map, design, alignment, contract, attribution, code thinking, scorecard) are the main line; C1–C7 are outputs/constraints, not the whole skill.

## 20. One sentence

**Reproduce claims with evidence, align protocols before comparing, and attribute differences before believing or blaming.**
