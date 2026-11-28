# Training dynamics

| item | value | evidence |
|---|---|---|
| optimizer / param groups |  |  |
| LR / schedule / warmup |  |  |
| batch / effective batch |  |  |
| grad clip / AMP / EMA |  |  |
| epochs / early stop |  |  |
| model selection |  |  |
| loss/grad/LR curves |  |  |
| overfit/crash/plateau |  |  |

## Diagnosis
- one-batch overfit:
- small-subset overfit:
- seed repeatability:
- AMP/TF32 toggle:
- batch/LR sensitivity:


## Commands to log (no core edits)
```python
# after loss.backward()
total = sum(p.grad.norm() ** 2 for p in model.parameters() if p.grad is not None) ** 0.5
print(epoch, lr_scheduler.get_last_lr(), total.item())
# before optimizer.step(): print loss items, LR, grad norm
```
Record curves to CSV/JSON; do not rely on eyeballing.
