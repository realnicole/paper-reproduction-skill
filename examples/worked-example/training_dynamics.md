# Training dynamics (synthetic)

| item | value |
|---|---|
| optimizer | AdamW |
| LR/schedule | 1e-3 cosine, warmup 5% |
| batch/effective | 32 |
| grad clip | 1.0 |
| AMP | off (to remove a confound) |
| selection | source-val |
| curves | loss decreasing; val plateau at epoch 80 |

> Synthetic example.
