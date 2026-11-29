# PPT layout checklist

## Before generating

- [ ] Slide size fixed (16:9), title/body/table font sizes fixed.
- [ ] One message per page; result pages start with a one-sentence conclusion.
- [ ] Every result page has a real result figure; target picture area ≥50%.
- [ ] Paper figures labelled “论文原图，仅参考”.
- [ ] Paper numbers and reproduction numbers in separate columns.
- [ ] No speaker notes unless the user explicitly asks for them.
- [ ] No local paths, server paths, run directories, or image filenames in slide text/footers.

## Run the checker

```bash
python scripts/check_pptx.py <deck>.pptx --strict \
  --min-picture-area 0.5 --picture-pages 7-13
```

It flags:

- picture covering text/table,
- picture-on-picture overlap (unless `--allow-picture-overlap`),
- shapes outside the slide,
- speaker notes,
- local/file references,
- AI-style phrases,
- result pages below the picture-area target.

## Manual visual pass

- [ ] Open the deck and check every result page at presentation size.
- [ ] No image hides a table cell, bullet, title, or page number.
- [ ] Intentional insets have a label and do not cover readable content.
- [ ] Figure axes/units/legends are readable; no cut-off labels.
- [ ] Tables fit; no cell text overflow.
- [ ] Conclusion page has no “下一步/进行中/计划”.
- [ ] Negative results are in the main story: source-val vs target-best, variance, second dataset.
- [ ] Sanitized: no paths, notes, unpublished data, or private screenshots.
