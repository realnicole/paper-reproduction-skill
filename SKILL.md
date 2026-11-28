---
name: paper-reproduction
description: Reproduce deep learning papers end-to-end from a paper or GitHub repository link. Use when the user asks to reproduce a paper, provides a repo link, or wants reproduction metrics, figures, a code-reading guide, a review, and a group-meeting report. Always asks for a time budget first; never modifies the paper's core code; keeps every claim traceable to logs/metrics/figures; updates an HTML paper-knowledge site; and asks whether to generate a group-meeting PPT.
---

# Paper Reproduction Skill

A general workflow for reproducing deep learning papers. It is designed for a student in a research group: the output must be something you can defend in a group meeting, not just a model that runs.

## 0. When this skill triggers

Use this skill when the user:

- sends a paper link or a GitHub repository and asks to reproduce it;
- asks "复现这篇论文" / "把这篇论文跑一下" / "看看这篇论文的代码";
- wants reproduction metrics, qualitative figures, a code-reading guide, a review, or a group-meeting report for a paper.

Do **not** use it for a pure literature summary without code/data; use the literature skill instead (see `docs/技能使用手册.md`).

## 1. Hard-coded red lines (C5)

These are non-negotiable. If a step would violate them, stop and ask the user.

1. **Do not modify the paper's core code** — model architecture, loss functions, training loop, or data-processing logic. The only allowed changes are **input/hyperparameter changes for comparison experiments**, and each change must be recorded with what/why in `04_logs/change_log.md`.
2. **Ask before doing anything irreversible or uncertain** — deleting repos, overwriting weights, force-pushing, installing system packages on a shared server, or patching a code bug. When in doubt, ask; do not guess.
3. **Every conclusion must have evidence** — the exact command, log line, metric file, figure, or checkpoint. Never invent numbers, curves, citations, or "it probably works". If something was not run, write "未运行/未验证".
4. **No defensive language** — do not blame the user, the environment, or the paper to hide a failure. State what failed, what you checked, and what you need.
5. **Critically question the result** — a high metric can come from leakage, a wrong split, a transductive model-selection protocol, or a bug. Check the protocol before celebrating the number.
6. **Propose better approaches** — if you see a better experiment, a cleaner data protocol, or a higher-value direction, explain the reason and let the user decide. Do not silently change the plan.
7. **Respect licenses and privacy** — record the repository license; do not upload datasets/weights that are not redistributable; do not put API keys or private data in the repo.
8. **Sanitize public artifacts** — no local absolute paths, usernames, lab names, private dataset paths, API keys, or personal screenshots in the public skill/docs/site. Use `<workspace>`, `<skills-dir>`, `<paper-materials>` placeholders; case studies must use public papers or anonymized data.

## 2. Ask for the time budget first (C1)

Before cloning or planning, use `AskUserQuestion` (if available; otherwise ask in chat) with three options:

| Option | Time | Depth |
|---|---|---|
| 仅推理/冒烟 | 2–4 小时 | Use released weights if available; one dataset; one qualitative figure; no full training |
| 完整训练（单数据集/单种子） | 1–3 天 | Train baseline on one dataset; metrics + curves + maps; no multi-seed/comparisons unless time remains |
| 完整复现 + 对比/消融 | 1–2 周 | Multi-dataset, multi-seed, hyperparameter comparisons; ablations only if the user explicitly approves code changes |

If the paper has no released weights, "仅推理" is impossible; say so and propose the training option. Record the chosen depth and the available GPU/data/time in `00_meta/meta.json`.


## 2.5 Seven-skill stack (optional, external)

This skill **orchestrates** seven external research skills; it does not vendor their code (licenses/size/upstream). Install them once:

```bash
python scripts/setup_skills.py --dest ./skills
# if GitHub HTTPS is blocked:
python scripts/setup_skills.py --dest ./skills --ssh
```

| id | When to use | Entry (relative to `<skills-dir>/`) |
|---|---|---|
| supervisor | literature, idea/plan critique, writing, review, figure design | `supervisor/skills/README.md` |
| arxiv | related-work search, paper metadata/PDF | `arxiv/SKILL.md` |
| paperbanana | method/motivation diagram drafts (bitmap) | `paperbanana/skill/SKILL.md` |
| figures4papers | paper-grade data plots (bars/lines/heatmaps/multi-panel) | `figures4papers/scientific-figure-making/SKILL.md` |
| paper-orchestra | paper draft pipeline (LaTeX), after evidence is complete | `paper-orchestra/README.md` |
| autoresearch | **new experiments, not reproduction**; isolated branch/container/GPU | `autoresearch/program.md` |
| ai-research-skills | ideation, ml-paper-writing, academic-plotting, ARA audit/review | `ai-research-skills/README.md` |

Rules:
- External skills **do not override the red lines**; they produce suggestions/drafts, not evidence.
- `arxiv` abstracts are not full-text evidence; `paper-orchestra` citations, `PaperBanana` labels, and `figures4papers` numbers must be verified against the paper/logs.
- `autoresearch` is not for reproducing someone else's paper; if used, isolate it from the paper repo.
- Full stage mapping and invocation examples: `docs/技能集成.md`.

## 3. Repository audit without modification (C1)

1. Clone the repository. If HTTPS is blocked, use the user's SSH key; record the clone URL and commit hash. Do not delete or overwrite an existing clone.
2. Read in this order: `README`, dataset/requirements files, entry script (`train*.py`), dataset loader, model definition, loss, metrics, inference/eval.
3. Record in `01_repo_audit/repo_audit.md`:
   - repo URL, commit, license;
   - dependencies and versions;
   - datasets, download links, expected counts/classes;
   - pretrained weights availability;
   - exact training/testing commands from README;
   - reported metrics;
   - **suspected code bugs/compat issues** (do not patch yet): Python-version issues, deprecated APIs, hard-coded paths, missing model saving, model-selection protocol, data orientation, train/test split.
4. Compute hashes of core files (`train`, model, dataset, loss) so later diffs are provable.
5. If a bug is certain, report it with file:line and the exact error. Propose either a runtime shim or a minimal work-copy patch; ask the user before editing anything.

6. Run `python scripts/audit_repo.py <repo>` and save its output to `01_repo_audit/auto_audit.md`; read `docs/高频复现模式.md` before deciding what to fix. The audit is read-only.

## 4. Reproduction plan

Use `templates/repro_plan.md`. Include:

- task/dataset/source-target; expected metrics from the paper;
- depth chosen from the time budget;
- environment plan (Python/torch/CUDA, **not** blindly the README version if the GPU is newer);
- data plan (download, conversion, counts/classes verification);
- baseline command and expected duration;
- success criteria (e.g., OA within X points, Kappa within Y, qualitative maps consistent);
- risks (missing weights/data, shared GPU, code bugs, model-selection protocol);
- what will **not** be done if time is short (state it explicitly).

Use the experiment checklist from `docs/论文图片理解.md` (420 slide): setup, parameter sensitivity, quantitative, qualitative, ablation, auxiliary t-SNE/attention/heatmap, complexity, time. Mark each as must/optional/not-run.

Ask the user before starting a long GPU job on a shared server. Do not hold an interactive session idle; use `tmux`/`nohup`, record the command, and release the connection.

## 5. Environment and data

1. Create an isolated environment (conda/venv). Record exact versions in `02_env/env.md`: OS, GPU/driver, CUDA, Python, torch/torchvision, numpy/scipy/scikit-learn, other deps.
2. Download data/weights. Verify:
   - file sizes/checksums;
   - variable names (`ori_data`/`map` if the repo expects them);
   - shapes/orientation (channels-first vs channels-last);
   - class counts and total labeled pixels against the paper.
3. If conversion is needed (e.g., MATLAB v5 → HDF5 v7.3), write a small data-prep script and document it. This is data preparation, not a core-code change.
4. Run a **one-batch smoke test** (CPU or smallest GPU job) before the full run: dataset shape/labels, model forward shape, loss finite, no CUDA OOM.
5. Do not "fix" a data problem by changing the paper's data-processing logic; fix the data or the environment, and record it.

## 6. Baseline run and evidence

1. Run the paper's documented baseline with the paper's hyperparameters first. If the README and the paper disagree, run the documented recipe and record the disagreement.
2. Save:
   - full command, commit, environment, seed, timestamp;
   - stdout/stderr log in `04_logs/`;
   - metrics in `05_metrics/metrics.csv` with columns `metric,paper_value,repro_value,source,notes`;
   - qualitative maps/figures in `06_results/`;
   - checkpoints if the code saves them; if it does not, use a work copy/runtime shim **only for saving**, with a diff.
3. Compare with the paper:
   - OA/AA/Kappa and per-class accuracy;
   - training curves and target metrics;
   - qualitative map vs GT vs paper figure;
   - model-selection protocol (source-val vs target-best; transductive or not).
4. If the result is far off, diagnose in this order: data/version → command → environment → code bug → paper's protocol. Do not jump to "the paper is wrong" without evidence.
5. Never report a best epoch without saying how it was selected. If the code selects on the target domain, label it "transductive/target-selected"; if on source validation, label it "source-val-selected".

## 7. Comparison experiments (depth-dependent)

Only change **input data or hyperparameters**, one variable at a time. For every run record:

- what changed (exact CLI/config), why, and the hypothesis;
- what stayed the same (seed, split, epochs, data);
- the result and whether it supports/refutes the hypothesis.

Prefer:
- multi-seed baseline (3 seeds) → mean±std;
- one or two paper-table rows (e.g., λ=1e-2 vs 1e0) to check the trend;
- a model-selection protocol diagnostic if the code's selection is questionable (save the target-best checkpoint in a work copy, clearly labeled as a protocol diagnostic, not the baseline).

Do not run ablations that require changing the model/loss unless the user explicitly approves and the diff is recorded. Do not cherry-pick seeds; report all seeds and the mean±std.

## 8. Analysis and discussion (C2/C3)

Write `10_report/results_report.md` and `07_code_guide/code_guide.md`.

**Paper introduction (C2)**
- research problem, method, datasets, metrics;
- module-by-module design, mapped to file/function/line; use the paper's method figure and code, **not** the 420 slide as a module diagram;
- one qualitative result map from your run;
- a motivation figure/paragraph following the 422 advice ("motivation → Figure 1").

**Innovation, limitations, idea inspiration (C3)**
- use `docs/论文图片理解.md`:
  - 419: four idea-generation patterns (problem-driven, patching, inspiration/analogy, counter-intuitive);
  - 423: claim → evidence → experiment closed loop; identify missing evidence;
  - 424: problem → module → contribution → experiment four-column table;
- use the simulated-review skill (from `docs/技能使用手册.md`) for a reviewer-style critique;
- write `08_review/review.md` and `09_innovation/innovation.md`;
- explicitly separate **paper claims**, **our evidence**, and **our speculation**.

## 9. HTML knowledge site (C4)

The repo ships a static site at `site/`. After each reproduction:

1. Add an entry to `site/papers.json` using `templates/site_entry.json` as the schema. Required fields: title, venue/year, task, method, datasets, metrics (paper vs reproduction), innovations, limitations, logic, connections to other papers, future directions, figures.
2. Copy the selected figures into `site/figures/` with stable names; reference them relatively.
3. Run `python scripts/build_site.py` (or `python site/build_site.py`) to regenerate `site/index.html`.
4. Open `site/index.html` locally (no server required; the page is self-contained).
5. The site must show the **reproduction** numbers and clearly mark paper numbers vs ours; do not mix them.

The site is the persistent knowledge base: every future reproduction appends an entry and rebuilds. Keep the JSON schema backward compatible.

## 10. Artifact classification (C6)

Use `python scripts/init_repro.py --slug <paper-slug> --title ... --repo ...` to create:

```text
repro/<slug>/
  00_meta/meta.json
  01_repo_audit/repo_audit.md
  02_env/env.md
  03_data/data.md
  04_logs/run_log.md, change_log.md
  05_metrics/metrics.csv
  06_results/                  # figures, maps, checkpoints
  07_code_guide/code_guide.md
  08_review/review.md
  09_innovation/innovation.md
  10_report/results_report.md
  11_site/site_entry.json
  12_ppt/ppt_outline.md
```

Run `python scripts/check_evidence.py repro/<slug>` before delivery: every metric in `metrics.csv` must have a source file; rows without a source are flagged.

## 11. Ask about the group-meeting PPT (C7)

After the report and site are done, ask:

> "是否需要生成组会汇报 PPT？"

If yes, use `templates/ppt_outline.md` and `python-pptx`; follow the user's style (理工科、简洁、不要大段空白、结果图必须真实). Do not generate a PPT before asking. If the user says no, stop.

## 12. Multi-agent and resource rules

- Parallelize: literature/skill research, image reading, site content drafting, and independent code reading.
- Serialize: GPU training; do not launch two memory-heavy jobs on one GPU without checking memory. Use one job at a time unless the user approves.
- Sub-agents must not edit the paper's repository or push; they return summaries/patches for the main agent to apply after approval.
- Do not hold a shared server session idle; use `tmux`/`nohup`, log to files, and release the connection.
- At the end, report: what ran, what did not, where the evidence is, and what is uncertain.

## 12.5 Public sanitization

Before publishing the skill, docs, site, or any report:

- remove local absolute paths (`/home/...`, `C:\...`, `D:/...`), usernames, lab names, server addresses, and personal screenshots;
- replace with `<workspace>`, `<skills-dir>`, `<paper-materials>`, `<repo-url>`;
- case studies must use public papers or anonymized data; paper figures must be marked "论文原图，仅参考";
- never publish API keys, private dataset paths, or the user's WeChat filenames;
- old git history may still contain previous versions; if a clean public history is required, ask before rewriting history/force-pushing.

## 13. Minimum delivery checklist

- [ ] time budget recorded; depth chosen;
- [ ] repo audit with commit and code-issue list;
- [ ] environment/data verified; smoke test passed;
- [ ] baseline log + metrics + qualitative figure;
- [ ] paper vs reproduction table; per-class/confusion/training curves as available;
- [ ] comparisons (if depth) with what/why and one-variable-at-a-time;
- [ ] code guide (file/function/line, data flow, breakpoints);
- [ ] review/innovation with claim-evidence separation;
- [ ] site JSON entry + rebuilt `site/index.html`;
- [ ] `check_evidence.py` passes (or all exceptions explained);
- [ ] asked about PPT;
- [ ] public artifacts sanitized (no local paths/usernames/PII);
- [ ] no core code modified; all work-copy diffs recorded.
