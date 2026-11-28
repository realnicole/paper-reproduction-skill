# Changelog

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
