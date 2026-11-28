# paper-reproduction-skill

A general, evidence-first workflow for reproducing deep learning papers. Give it a paper or GitHub link; it asks for a time budget, audits the repo without modifying core code, prepares the environment/data, runs a baseline, records metrics/figures, supports multi-seed and hyperparameter comparisons, writes a code-reading guide and a review, updates a static knowledge site, and asks whether to generate a group-meeting deck.

> Repository: `https://github.com/<your-account>/paper-reproduction-skill`  
> This is a reusable skill, not a paper-specific project. Examples in `site/` use public papers and can be replaced or deleted.

## What is included

| Path | Purpose |
|---|---|
| `SKILL.md` | The skill itself (C1–C7, red lines, stages, checks) |
| `docs/技能说明.md` | Detailed trigger/output/C1–C7 mapping |
| `docs/复现检查清单.md` | Delivery checklist |
| `docs/技能使用手册.md` | The seven external research skills: purpose, invocation, pipelines |
| `docs/技能集成.md` | How the seven skills plug into each reproduction stage |
| `docs/高频复现模式.md` | Distilled reproduction pitfalls (compat, data, selection, seeds, evidence) |
| `docs/论文图片理解.md` | How to use the paper-writing/experiment-design slides (419–424) |
| `templates/` | Plan, logs, change log, metrics CSV, report, code guide, review, innovation, site entry, PPT outline |
| `scripts/` | Workspace init, repo audit, evidence check, site build, skill setup |
| `site/` | Static HTML knowledge base (`index.html`) seeded with two public-paper examples |

## Install / trigger

Copy the repo to your Agent's skill directory:

```bash
cp -r <path-to-repo> ~/.claude/skills/paper-reproduction
```

Or reference the file directly:

```text
Read paper-reproduction-skill/SKILL.md and reproduce this paper: <paper-or-repo-link>
```

Natural-language triggers:

- “复现这篇论文：<repo>”
- “跑一下这篇论文的代码，给我指标、图、代码讲解”
- “按 paper-reproduction 复现，我有 3 天 / 1 周”
- “先问我时间预算再开始”

The first action is always a time-budget question:

| Option | Time | Depth |
|---|---|---|
| 仅推理/冒烟 | 2–4 小时 | released weights + one dataset; no full training |
| 完整训练（单数据集/单种子） | 1–3 天 | baseline + metrics/curves/maps |
| 完整复现 + 对比/消融 | 1–2 周 | multi-dataset, multi-seed, hyperparameter comparisons |

## The seven-skill stack (optional, external)

The skill **orchestrates** seven public research-skill repos; it does not vendor them. Install once:

```bash
python scripts/setup_skills.py --dest ./skills
# if GitHub HTTPS is blocked:
python scripts/setup_skills.py --dest ./skills --ssh
```

| id | Role | Entry (relative to `<skills-dir>/`) |
|---|---|---|
| supervisor | literature, plan/idea critique, writing, review, figure design | `supervisor/skills/README.md` |
| arxiv | related-work search, metadata/PDF | `arxiv/SKILL.md` |
| paperbanana | method/motivation diagram drafts (bitmap) | `paperbanana/skill/SKILL.md` |
| figures4papers | paper-grade data plots | `figures4papers/scientific-figure-making/SKILL.md` |
| paper-orchestra | paper draft pipeline (LaTeX) | `paper-orchestra/README.md` |
| autoresearch | new experiments only, isolated GPU/branch | `autoresearch/program.md` |
| ai-research-skills | ideation, writing, plotting, ARA audit/review | `ai-research-skills/README.md` |

Stage mapping and invocation examples: [`docs/技能集成.md`](docs/技能集成.md). External skills do not override the red lines; their citations/figures/numbers must be verified against the paper/logs.

## Distilled reproduction patterns

Run the read-only audit on any repo:

```bash
python scripts/audit_repo.py <paper-repo> > auto_audit.md
```

It flags common issues such as Python-2 `.next()`, `torch.load` without `weights_only`, missing `torch.save`, hard-coded paths, data-reader clues, seed handling, and split logic. Full symptom/check/fix table: [`docs/高频复现模式.md`](docs/高频复现模式.md).

Key patterns:

- **Compatibility**: `.next()` and torch `weights_only` are common; prefer a runtime shim over editing source.
- **Data**: verify `.mat` v5 vs v7.3, keys (`ori_data`/`map`), orientation, and per-class counts against the paper before training.
- **Checkpoints**: many repos never call `torch.save`; add saving in a work copy and record the diff.
- **Model selection**: distinguish target-best (transductive) from source-val `best.pkl`; report both and label a protocol diagnostic separately.
- **Seeds**: report mean±std over at least 3 seeds; a single best run is not the mean.
- **Class-level evidence**: aggregate OA can hide a collapsed class; always show per-class/confusion.
- **Evidence**: every metric row in `05_metrics/metrics.csv` needs a source; run `check_evidence.py --strict`.

## Output layout

```text
repro/<slug>/
  00_meta/meta.json
  01_repo_audit/repo_audit.md, auto_audit.md
  02_env/env.md
  03_data/data.md
  04_logs/run_log.md, change_log.md
  05_metrics/metrics.csv
  06_results/            # figures, maps, checkpoints
  07_code_guide/code_guide.md
  08_review/review.md
  09_innovation/innovation.md
  10_report/results_report.md
  11_site/site_entry.json
  12_ppt/ppt_outline.md
```

Run `python scripts/check_evidence.py repro/<slug> --strict` before delivery.

## HTML knowledge base

Open [`site/index.html`](site/index.html) locally (no server needed). It contains paper cards with innovations, limitations, method, logic, connections, future directions, paper-vs-reproduction metrics, and result figures.

Update:

```bash
python scripts/build_site.py
# or append an entry:
python scripts/add_paper.py --entry <entry.json>
```

Schema: `templates/site_entry.json`. **Paper numbers and reproduction numbers must stay separate; no unrun results.**

## C1–C7 at a glance

| ID | Capability |
|---|---|
| C1 | Ask time budget → depth; audit env/data; baseline; test |
| C2 | Paper introduction, module-to-code mapping, qualitative result figures |
| C3 | Innovations, limitations, reviewer-style critique, idea generation (419/423/424) |
| C4 | Static HTML knowledge site, appended/rebuild on every reproduction |
| C5 | Hard-coded red lines (no core-code edits, evidence, no defensiveness) |
| C6 | Classified artifact directories |
| C7 | Ask whether to generate a group-meeting PPT |

## Privacy / sanitization

This repository must not contain local absolute paths, usernames, lab names, server addresses, WeChat/screenshot filenames, API keys, or private dataset paths. Use `<workspace>`, `<skills-dir>`, `<paper-materials>`, `<repo-url>` placeholders. Case studies use public papers; paper figures are marked “论文原图，仅参考”.

## License

MIT for this repo’s docs/templates/scripts. The seven external skills have their own licenses (e.g., Supervisor CC BY-NC-SA 4.0, figures4papers CC BY-NC 4.0, PaperBanana/paper-orchestra Apache-2.0); check before commercial use.
