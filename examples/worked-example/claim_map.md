# Claim map (synthetic)

| id | type | claim | paper evidence | experiment | metric/tolerance | code location | status | confidence | falsifier |
|---|---|---|---|---|---|---|---|---|---|
| C0 | main | ToyNet > ToyBaseline by >=2 OA | Table 1 | same split/eval, 3 seeds | OA ±1.0 | toynet/train.py:120 | partially | medium | OA diff <1 |
| C1 | supporting | ToyBlock adds >=1 OA | Table 2 | remove/restore block, same budget | OA ±1.0 | toynet/model.py:40 | untested | low | no gain after restore |

> Synthetic example; values are illustrative, not a real result.
