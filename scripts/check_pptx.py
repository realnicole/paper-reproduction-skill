#!/usr/bin/env python3
"""QA a reproduction/group-meeting deck: geometry, notes, paths, AI phrasing.

Typical use:
  python scripts/check_pptx.py deck.pptx --strict --min-picture-area 0.5 --picture-pages 7-13
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

PATH_RE = re.compile(r"(?:[A-Za-z]:[\\/]|/home/|/mnt/|/data/|runs/|复现结果图|\.png\b|\.pptx\b)")
AI_PATTERNS = [
    r"不是.{0,40}而是",
    r"不能.{0,25}要",
    r"关键不是",
    r"不等于",
    r"值得注意的是",
    r"综上所述",
    r"本质上",
    r"赋能",
    r"抓手",
]


def parse_pages(spec: str, n: int) -> set[int]:
    pages: set[int] = set()
    if not spec:
        return pages
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            lo, hi = int(a), int(b)
            pages.update(range(max(1, lo), min(n, hi) + 1))
        else:
            pages.add(int(part))
    return {p for p in pages if 1 <= p <= n}


def bbox(shape):
    return (int(shape.left), int(shape.top), int(shape.left + shape.width), int(shape.top + shape.height))


def overlap(a, b) -> int:
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0
    return (x1 - x0) * (y1 - y0)


def area(r) -> int:
    return max(0, r[2] - r[0]) * max(0, r[3] - r[1])


def text_of(shape) -> str:
    if shape.has_text_frame:
        return shape.text_frame.text
    if shape.has_table:
        return "\n".join(c.text for row in shape.table.rows for c in row.cells)
    return ""


def short(text: str, n=52) -> str:
    text = " ".join(text.split())
    return text[:n] + ("..." if len(text) > n else "")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="QA a .pptx for overlap, notes, paths, and AI phrasing.")
    ap.add_argument("pptx")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any finding remains")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--out", default="", help="write UTF-8 report")
    ap.add_argument("--allow-notes", action="store_true", help="do not flag speaker notes")
    ap.add_argument("--allow-paths", action="store_true", help="do not flag local/file references")
    ap.add_argument("--allow-ai", action="store_true", help="do not flag AI-style phrases")
    ap.add_argument("--allow-picture-overlap", action="store_true", help="allow intentional picture-on-picture insets")
    ap.add_argument("--min-picture-area", type=float, default=0.0,
                    help="required picture area fraction on --picture-pages, e.g. 0.5")
    ap.add_argument("--picture-pages", default="", help="pages requiring picture area, e.g. 7-13")
    ap.add_argument("--min-dpi", type=float, default=0.0, help="warn if displayed image DPI is below this")
    ap.add_argument("--tolerance", type=float, default=0.02,
                    help="overlap is flagged when intersection / smaller-shape area exceeds this")
    args = ap.parse_args()

    path = Path(args.pptx).resolve()
    prs = Presentation(str(path))
    n = len(prs.slides)
    pic_pages = parse_pages(args.picture_pages, n)
    findings = []
    rows = []
    notes_total = 0
    for page_no, slide in enumerate(prs.slides, 1):
        shapes = list(slide.shapes)
        pictures = []
        texts = []
        for idx, sh in enumerate(shapes):
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                pictures.append((idx, sh))
            if text_of(sh).strip():
                texts.append((idx, sh))

        pic_area = sum(area(bbox(sh)) for _, sh in pictures)
        ratio = pic_area / (prs.slide_width * prs.slide_height) if prs.slide_width and prs.slide_height else 0.0
        page_findings = []

        # 1) Picture covers text/table (later in z-order = on top).
        for pidx, pic in pictures:
            pr = bbox(pic)
            pa = max(1, area(pr))
            for tidx, other in texts:
                if other is pic or not (other.has_text_frame or other.has_table):
                    continue
                if pidx <= tidx:
                    continue
                inter = overlap(pr, bbox(other))
                if inter and inter / min(pa, area(bbox(other))) > args.tolerance:
                    page_findings.append(
                        f"picture covers text/table: pic#{pidx} over shape#{tidx} "
                        f"'{short(text_of(other))}' ({inter / min(pa, area(bbox(other))):.0%})"
                    )

        # 2) Picture-on-picture overlap (intentional insets can be allowed).
        if not args.allow_picture_overlap:
            for a in range(len(pictures)):
                for b in range(a + 1, len(pictures)):
                    ia, sa = pictures[a]
                    ib, sb = pictures[b]
                    inter = overlap(bbox(sa), bbox(sb))
                    if inter and inter / min(area(bbox(sa)), area(bbox(sb))) > args.tolerance:
                        page_findings.append(f"picture overlaps picture: pic#{ia} / pic#{ib} ({inter / min(area(bbox(sa)), area(bbox(sb))):.0%})")

        # 3) Off-slide geometry.
        sw, sh = prs.slide_width, prs.slide_height
        for idx, shape in enumerate(shapes):
            r = bbox(shape)
            if r[0] < -30000 or r[1] < -30000 or r[2] > sw + 30000 or r[3] > sh + 30000:
                page_findings.append(f"shape off-slide: #{idx} {shape.__class__.__name__}")

        # 4) Notes.
        note = ""
        if slide.has_notes_slide:
            note = slide.notes_slide.notes_text_frame.text.strip()
        if note:
            notes_total += 1
            if not args.allow_notes:
                page_findings.append(f"speaker notes present ({len(note)} chars)")

        # 5) Paths + AI phrasing in all text/table cells.
        all_text = "\n".join(text_of(sh) for _, sh in texts)
        if not args.allow_paths:
            for m in sorted(set(PATH_RE.findall(all_text))):
                page_findings.append(f"local/file reference: {m}")
        if not args.allow_ai:
            for pat in AI_PATTERNS:
                m = re.search(pat, all_text)
                if m:
                    page_findings.append(f"AI phrase: '{m.group(0)}'")

        # 6) Picture area target.
        if page_no in pic_pages and ratio + 1e-9 < args.min_picture_area:
            page_findings.append(f"picture area {ratio:.1%} < required {args.min_picture_area:.0%}")

        # 7) Effective DPI.
        if args.min_dpi > 0:
            for idx, pic in pictures:
                try:
                    px_w, _ = pic.image.size
                    dpi = px_w / (pic.width / 914400.0)
                    if dpi < args.min_dpi:
                        page_findings.append(f"image #{idx} effective DPI {dpi:.0f} < {args.min_dpi:.0f}")
                except Exception:
                    pass

        # 8) Empty/near-empty slide.
        if not pictures and not texts and not any(sh.has_table for sh in shapes):
            page_findings.append("empty slide (no picture, text, or table)")

        if page_findings:
            findings.append((page_no, page_findings))
        rows.append({
            "page": page_no,
            "pictures": len(pictures),
            "picture_area": round(ratio, 4),
            "notes": bool(note),
            "findings": page_findings,
        })

    result = {
        "file": str(path),
        "slides": n,
        "slides_with_notes": notes_total,
        "findings": [{"page": p, "items": items} for p, items in findings],
        "slides_detail": rows,
    }

    if args.json:
        text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    else:
        lines = [f"# PPT QA: {path.name}", "", f"- slides: {n}", f"- slides with notes: {notes_total}"]
        if pic_pages:
            lines.append(f"- picture-area pages: {sorted(pic_pages)}; target: {args.min_picture_area:.0%}")
        lines += ["", "## Findings"]
        if not findings:
            lines.append("- none")
        else:
            for p, items in findings:
                lines.append(f"### Page {p}")
                lines += [f"- {x}" for x in items]
        lines += ["", "## Slide summary", "| page | pictures | picture area | notes | findings |",
                  "|---:|---:|---:|---|---:|"]
        for r in rows:
            lines.append(f"| {r['page']} | {r['pictures']} | {r['picture_area']:.1%} | {'yes' if r['notes'] else 'no'} | {len(r['findings'])} |")
        text = "\n".join(lines) + "\n"

    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"[ok] wrote {args.out}")
    else:
        print(text, end="")
    return 1 if args.strict and findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
