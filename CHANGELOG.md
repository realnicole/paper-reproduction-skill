# Changelog

## 2.1.2 — presentation QA and data dtype lessons

- Added `scripts/check_pptx.py`: flags picture-over-text/table, picture-on-picture overlap, off-slide shapes, speaker notes, local/file paths, AI phrases, and result pages below a picture-area target.
- Added `templates/ppt_layout_checklist.md`; updated `templates/ppt_outline.md`, `templates/final_checklist.md`, `SKILL.md`, `README.md`, `docs/技能说明.md`, `docs/复现检查清单.md`.
- Added `templates/data.md` dtype checks: GT dtype, 1-based/0-based labels, `long()` casting, and `n_classes` as Python int.
- Added `docs/复盘_复现与组会汇报.md` with the real-project lessons.
- Tests: 9 passed, including a PPT picture-over-text regression.

## 2.1.1 — real-paper pilot fixes (LDGnet/SDEnet)

- `stats.py`: paired comparison now refuses different seed sets by default (previously it silently used the intersection); `--allow-partial-pairs` is explicit. Added a regression test.
- `audit_repo.py`: added `--out` with UTF-8 writing; Windows `>` redirection corrupts the em dash and Chinese output.
- Pilot on two real papers exposed: LDGnet target-label checkpoint selection (transductive), SDEnet source-val vs target-best gap, SDEnet generator `.eval()` crash, and retrospective-freeze governance limits. These are documented in the private pilot report, not published as paper results.
- Tests: 8 passed.

## 2.1.0 — review fixes (P0/P1)

- `check_contract.py`: seed requirements tied to target level (L0/L1 allow 1; L2+ require 3); verifies frozen `success_criteria` hash.
- `check_evidence.py`: separates `file:` (must exist) from `paper:`/`ref:`/`url:` (non-empty reference); no more false failure on paper values.
- `build_site.py`: header stats aggregated from `papers.json`; no Pavia/3-seed literals; empty state.
- Public `site/papers.json` cleared; unpublished case conclusions/figures removed from the public repo.
- `setup_skills.py`: verifies manifest entry/subskills; cleans partial clones; `--verify-only`/`--strict`.
- Exact subskill paths; removed `22...` placeholders.
- Added `scripts/trace_shapes.py` (shape/grad hooks), `scripts/stats.py` (mean/std/95% CI/paired test/Cohen's d), `scripts/freeze_criteria.py` (pre-registration hash).
- Templates now include hook commands and filled illustrative rows (`tensor_trace`, `training_dynamics`, `code_paper_reconciliation`).
- Added `examples/worked-example/` — a **synthetic** end-to-end P0–P9 fill-in reference (not a real paper/reproduction).
- Added `tests/test_scripts.py`, `CHANGELOG.md`, language policy, clean-room acceptance.

## 2.0.0 — expert refactor

- L0–L4 maturity/gates, claim map, experiment design, baseline alignment, repro contract, success criteria, attribution tree, critical review, scorecard.
- Expert code thinking: skeleton, hidden implementation details, tensor/gradient/training dynamics, code–paper reconciliation, engineering/numerics, script contract.
- Six input modes, four personas, generic placeholders; C1–C7 retained as compatibility.
- Seven-skill handoff/provenance.

## 1.0.0

- Initial paper-reproduction workflow.
