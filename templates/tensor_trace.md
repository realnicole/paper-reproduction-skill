# Tensor / gradient / memory trace

| stage | tensor | shape | dtype | mean/std | grad norm | memory | note |
|---|---|---|---|---|---|---|---|
| input |  |  |  |  |  |  |  |
| model out |  |  |  |  |  |  |  |
| loss |  |  |  |  |  |  |  |

## Checks
- [ ] one-batch overfit
- [ ] train/eval mode (BN/dropout)
- [ ] label/pred class order
- [ ] checkpoint keys/shapes
- [ ] AMP/deterministic toggle


## How to produce this (no core edits)
```bash
python scripts/trace_shapes.py --module <model_file.py> --factory build_model   --factory-args '{"num_classes": 7}' --shape 1,102,13,13 --grad   --out 01_repo_audit/tensor_trace.generated.md
```
Or use forward hooks in a runtime script:
```python
for name, m in model.named_modules():
    m.register_forward_hook(lambda mod, inp, out, n=name: print(n, getattr(out, "shape", None)))
```
Do not edit the paper's model; use a work copy/runtime hook and record the diff.

## Filled example (illustrative)
| stage | tensor | shape | dtype | mean/std | grad norm | memory | note |
|---|---|---|---|---|---|---|---|
| input | x | (8,102,13,13) | float32 | normalized | — | — | source patch |
| model out | logits | (8,7) | float32 | — | — | — | 7 classes |
| loss | CE | scalar | float32 | 1.42 | 1.0 | — | finite |
