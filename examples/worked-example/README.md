# Worked example (SYNTHETIC — format only)

> **This is not a real paper and not a real reproduction. Do not cite the numbers.**
> It exists to show how the P0–P9 templates are filled end-to-end.
> Replace every `Toy*` value with your paper/repo/data; keep the structure.

## P0–P9 map

| Phase | File |
|---|---|
| P0 intake | `input_intake.md` |
| P0 claim map | `claim_map.md` |
| P1 literature | `related_work.md` (not included; add with arxiv) |
| P2 design | `experiment_matrix.csv`, `success_criteria.md` |
| P3 code audit | `code_paper_reconciliation.md`, `tensor_trace.md` |
| P4 alignment | `baseline_alignment.md`, `metric_audit.md`, `data_leakage.md` |
| P5 run | `run_manifest.json`, `evidence_map.csv` |
| P6 comparison | `experiment_matrix.csv` actual rows |
| P7 attribution/critique | `difference_attribution.md`, `critical_review.md` |
| P8 scorecard/site | `repro_scorecard.md`, `site_entry.json` |
| P9 clean-room | `run_manifest.json` + `repro_contract.json` (add a second run) |

## How to use
1. Copy this directory into `repro/<your-slug>/` (or use it as a reference).
2. Replace ToyNet/ToyData with your paper.
3. Keep the “paper vs ours vs speculation” separation and the `source` fields.
4. Do not copy the synthetic numbers into a report.
