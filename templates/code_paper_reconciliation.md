# Code–paper reconciliation

| paper formula/sentence | code file:line | variable/function | input/output shape | discrepancy | impact | evidence |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |

## Priority
1. data/label/metric
2. loss weights/reduction
3. model order/norm/init
4. optimizer/schedule/AMP/EMA
5. eval/test-time/model selection
6. engineering/numerics

## Filled example (illustrative)
| paper formula/sentence | code file:line | variable/function | input/output shape | discrepancy | impact | evidence |
|---|---|---|---|---|---|---|
| "L = L_cls + λ L_align, λ=1e-2 for Pavia" | train.py:110 | loss | logits (B,K) | code default λ=1.0 | matches paper's worse row | CLI/config |
| "we apply LN before attention" | model.py:88 | ln_1 | (B,N,D) | paper says post-LN? | stability | forward hook |
