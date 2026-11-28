#!/usr/bin/env python3
"""Statistics for multi-seed reproduction metrics.

Input CSV (long format): method,seed,metric,value
Outputs per method/metric: n, mean, std, 95% CI; optional paired test.
"""
from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

try:
    from scipy import stats as st
except Exception:  # pragma: no cover
    st = None


def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def ci95(xs):
    if len(xs) < 2:
        return (float("nan"), float("nan"))
    m, s = mean(xs), sd(xs)
    if st is not None:
        crit = st.t.ppf(0.975, len(xs) - 1)
    else:
        crit = 1.96
    half = crit * s / math.sqrt(len(xs))
    return (m - half, m + half)


def main() -> int:
    ap = argparse.ArgumentParser(description="Mean/std/CI/paired test for seed metrics.")
    ap.add_argument("csv")
    ap.add_argument("--metric", default="", help="restrict to one metric")
    ap.add_argument("--compare", nargs=2, metavar=("A", "B"), default=None)
    ap.add_argument("--allow-partial-pairs", action="store_true",
                    help="allow a paired test on the seed intersection when A and B have different seed sets")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    groups = defaultdict(list)  # (method, metric) -> [(seed, value)]
    with Path(args.csv).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if not row.get("method") or not row.get("metric"):
                continue
            if args.metric and row["metric"] != args.metric:
                continue
            groups[(row["method"], row["metric"])].append((row["seed"], float(row["value"])))

    lines = ["# Seed statistics", "", "| method | metric | n | mean | std | 95% CI |", "|---|---|---:|---:|---:|---|"]
    for (method, metric), pairs in sorted(groups.items()):
        vals = [v for _, v in pairs]
        lo, hi = ci95(vals)
        lines.append(f"| {method} | {metric} | {len(vals)} | {mean(vals):.4f} | {sd(vals):.4f} | [{lo:.4f}, {hi:.4f}] |")

    if args.compare:
        a, b = args.compare
        lines += ["", f"## Paired comparison: {a} vs {b}", ""]
        metrics = sorted({m for (meth, m) in groups if meth in (a, b)})
        for metric in metrics:
            da = dict(groups.get((a, metric), []))
            db = dict(groups.get((b, metric), []))
            sa, sb = set(da), set(db)
            if sa != sb and not args.allow_partial_pairs:
                lines.append(
                    f"- {metric}: seed sets differ (A={sorted(sa)}, B={sorted(sb)}); "
                    "paired test skipped. A paired test is only valid on matched seeds. "
                    "Use --allow-partial-pairs only if the intersection is a pre-specified paired subset."
                )
                continue
            seeds = sorted(sa & sb)
            if len(seeds) < 2:
                lines.append(f"- {metric}: not enough paired seeds ({len(seeds)})")
                continue
            xs = [da[s] for s in seeds]
            ys = [db[s] for s in seeds]
            diff = [x - y for x, y in zip(xs, ys)]
            d = mean(diff) / sd(diff) if sd(diff) > 0 else float("nan")
            if st is not None:
                t, p = st.ttest_rel(xs, ys)
                lines.append(f"- {metric}: mean diff={mean(diff):.4f}, paired t={t:.3f}, p={p:.4g}, Cohen's d={d:.3f}, n={len(seeds)}")
            else:
                lines.append(f"- {metric}: mean diff={mean(diff):.4f}, Cohen's d={d:.3f}, n={len(seeds)} (scipy unavailable; no p-value)")

    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"[ok] wrote {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    raise SystemExit(main())
