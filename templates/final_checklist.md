# Final checklist（G0–G4）

## G0 Intake / contract / claim
- [ ] persona / mode / time / GPU / data / weights
- [ ] C0/C1/C2/C3 claim map; each C0 has experiment/metric/tolerance/code/falsifier
- [ ] metric definitions + protocol + repro_contract

## G1 Alignment / smoke
- [ ] official oracle (or explicitly unavailable)
- [ ] data/split/preprocess/label mapping/metric/test-time/model-selection aligned
- [ ] data leakage audit
- [ ] baseline same-protocol plan
- [ ] one-batch smoke
- [ ] code–paper reconciliation

## G2 Baseline
- [ ] documented recipe vs paper-best difference recorded
- [ ] run manifest + logs + metrics + figures
- [ ] multi-seed mean±std/CI (per depth)
- [ ] metric_status and claim_status separated

## G3 Claims / controls
- [ ] C0/C1 evidence
- [ ] ablations/controls/negative controls
- [ ] same-protocol baseline or explicit limitation
- [ ] sensitivity
- [ ] qualitative rubric

## G4 Attribution / critique / scorecard
- [ ] factor tree with evidence/confidence
- [ ] leakage/fairness/statistics/transductive/cherry-pick review
- [ ] falsification
- [ ] scorecard L0–L4
- [ ] unrun/uncertain list
- [ ] evidence check
- [ ] site/PPT asked; public artifacts sanitized
- [ ] PPT: `check_pptx.py --strict`; result figure area ≥50%; no picture/text/table overlap; no notes/paths/AI phrases
- [ ] no core code edits; diffs recorded
