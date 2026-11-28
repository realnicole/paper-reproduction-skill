# Code–paper reconciliation (synthetic)

| paper | code | variable | shape | discrepancy | impact | evidence |
|---|---|---|---|---|---|---|
| ToyBlock uses LN before attention | model.py:40 | ln_1 | (B,N,D) | code post-LN | stability | hook |
| loss weight 0.5 | train.py:80 | loss | (B,K) | default 1.0 | C0 delta | config |

> Synthetic example; replace file:line with real.
