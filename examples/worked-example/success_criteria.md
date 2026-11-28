# Success criteria (synthetic; frozen example)

## Numeric
- C0: ToyNet OA - ToyBaseline OA >= 2.0; tolerance ±1.0 (synthetic).
- C1: ToyBlock on/off delta >= 1.0; same budget.

## Direction / effect
- C0 direction must hold with 95% CI not crossing 0.
- baseline: same data/split/eval/budget.

## Stability
- seeds 0,1,2; mean±std and 95% CI.

## Claim status rule
- supported: direction + tolerance + same protocol;
- partial: metric close but protocol differs;
- refuted: direction reversed/CI crosses 0;
- untested: no run.

> Synthetic example; not a real pre-registration for a paper.
