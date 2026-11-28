# Tensor trace (synthetic)

| stage | tensor | shape | grad norm | note |
|---|---|---|---|---|
| input | x | (8,3,32,32) | — | ToyData |
| block | h | (8,64,16,16) | 2.3 | after LN |
| logits | y | (8,3) | 1.0 | 3 classes |

Command: `python scripts/trace_shapes.py --module toynet/model.py --factory build_model --shape 8,3,32,32 --grad`

> Synthetic example.
