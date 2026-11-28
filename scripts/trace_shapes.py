#!/usr/bin/env python3
"""Forward/backward shape & gradient trace for a model factory (read-only).

This imports and runs the user's model code. Run it in a disposable environment
or a work tree; it does not modify the repo. It is deliberately generic: you
provide a Python file, a factory callable, and an input shape; the factory may
accept JSON kwargs.

Example (self-test):
  python scripts/trace_shapes.py --demo
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # do not leave __pycache__ in the paper repo


def main() -> int:
    ap = argparse.ArgumentParser(description="Trace shapes/gradients of a PyTorch model factory.")
    ap.add_argument("--module", default="", help="path to a .py file containing the model factory")
    ap.add_argument("--factory", default="build_model", help="callable name in the module")
    ap.add_argument("--factory-args", default="{}", help="JSON kwargs for the factory")
    ap.add_argument("--shape", default="1,3,224,224", help="input shape, comma separated")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--grad", action="store_true", help="run backward and report grad norms")
    ap.add_argument("--out", default="")
    ap.add_argument("--demo", action="store_true", help="self-test with a tiny Sequential model")
    args = ap.parse_args()

    import torch
    import torch.nn as nn

    if args.demo:
        model = nn.Sequential(nn.Conv2d(3, 8, 3, padding=1), nn.ReLU(), nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(8, 3))
        shape = (1, 3, 16, 16)
    else:
        if not args.module:
            print("[error] --module is required unless --demo", file=sys.stderr)
            return 2
        path = Path(args.module).resolve()
        spec = importlib.util.spec_from_file_location("paper_model_for_trace", path)
        if spec is None or spec.loader is None:
            print(f"[error] cannot import {path}", file=sys.stderr)
            return 2
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        factory = getattr(mod, args.factory, None)
        if not callable(factory):
            print(f"[error] factory not callable: {args.factory}", file=sys.stderr)
            return 2
        kwargs = json.loads(args.factory_args)
        model = factory(**kwargs)
        shape = tuple(int(x) for x in args.shape.split(","))

    model = model.to(args.device)
    model.train(False)
    x = torch.randn(*shape, device=args.device)
    records = []
    hooks = []

    def hook(name):
        def fn(module, inputs, output):
            if isinstance(output, torch.Tensor):
                records.append((name, module.__class__.__name__, tuple(output.shape), sum(p.numel() for p in module.parameters(recurse=False))))
            elif isinstance(output, (tuple, list)):
                for o in output:
                    if isinstance(o, torch.Tensor):
                        records.append((name, module.__class__.__name__, tuple(o.shape), sum(p.numel() for p in module.parameters(recurse=False))))
                        break
        return fn

    for name, module in model.named_modules():
        if len(list(module.children())) == 0:
            hooks.append(module.register_forward_hook(hook(name or "<root>")))
    try:
        out = model(x)
    finally:
        for h in hooks:
            h.remove()

    grad_rows = {}
    if args.grad:
        if isinstance(out, (tuple, list)):
            out = out[0]
        if not isinstance(out, torch.Tensor):
            print("[error] output is not a tensor/tuple of tensors; cannot backward", file=sys.stderr)
            return 2
        model.zero_grad(set_to_none=True)
        out.float().sum().backward()
        grad_rows = {name: (None if p.grad is None else float(p.grad.norm())) for name, p in model.named_parameters()}

    lines = ["# Tensor trace", "", f"- input: {tuple(shape)}", f"- device: {args.device}", f"- grad: {args.grad}", "",
             "| layer | type | output shape | params |", "|---|---|---|---:|"]
    for name, typ, shp, n in records:
        lines.append(f"| {name} | {typ} | {shp} | {n} |")
    if args.grad:
        lines += ["", "## Grad norms", "", "| parameter | grad norm |", "|---|---:|"]
        for name, g in grad_rows.items():
            lines.append(f"| {name} | {g} |")
    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"[ok] wrote {args.out} ({len(records)} layers)")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
