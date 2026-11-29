# 组会 PPT 大纲：<paper>

1. 标题/论文信息
2. 研究问题与动机（422：首页动机图）
3. 方法总览（论文方法图 + 代码模块对应，标“论文原图，仅参考”）
4. 复现协议（数据/种子/指标/模型选择）
5. 主结果（论文 vs 复现；先写一句结论）
6. 训练曲线/混淆矩阵（图 ≥50% 页面）
7. 定性结果图（图 ≥50% 页面）
8. 归因（类级 + 协议/种子，两条因果链）
9. 424 问题—模块—贡献—证据
10. 423 研究闭环与缺口
11. 419 复现后的 idea 入口
12. 结论（只写结论，不写“下一步”）

Rules:
- Result pages: conclusion sentence first; 2–3 bullets; real figure ≥50% area.
- Paper values vs reproduction values in separate columns; n=3 or “single run”.
- Paper figures labelled “论文原图，仅参考”.
- No speaker notes, local/server paths, or data-source footers.
- Run `python scripts/check_pptx.py <deck>.pptx --strict --min-picture-area 0.5 --picture-pages 7-13` before delivery.
- Use `templates/ppt_layout_checklist.md`.
