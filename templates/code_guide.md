# Code reading guide

## 0. Ladder
L1 run → L2 call graph → L3 shape/grad → L4 paper reconciliation → L5 dynamics → L6 diagnostic modifications.

## 1. Skeleton
entry/config → data → model → loss → train/infer → metric.

## 2. Data
split/preprocess/aug/label mapping/ignored labels/sampler.

## 3. Model
forward shapes/order/norm/init/pretrained/frozen.

## 4. Loss
weights/reduction/temperature/stop-gradient.

## 5. Training
optimizer/schedule/warmup/clip/EMA/AMP/batch/selection.

## 6. Code–paper reconciliation
| paper | code | shape | discrepancy | impact |
|---|---|---|---|---|

## 7. Tensor/training dynamics
shapes/grad/memory/curves.

## 8. Breakpoints/instrumentation
hooks/prints; no core edits; diff.

## 9. Anti-patterns
hardcoded paths, test-set tuning, best-only, silent default changes.
