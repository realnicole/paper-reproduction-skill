# HTML 知识库

打开 `index.html` 即可（纯静态，无需服务器）。

## 更新

1. 编辑/追加 `papers.json`（schema 见 `templates/site_entry.json`）；
2. 把新图放到 `site/figures/`，在 JSON 里写相对路径 `figures/xxx.png`；
3. 运行：

```bash
python scripts/build_site.py
```

页面会重新生成。也可以用 `python scripts/add_paper.py --entry <entry.json>` 追加并自动重建。

## 内容原则

- 每篇论文包含：创新点、不足、实验方法、研究逻辑、与其他论文的联系、可发展方向；
- 论文数值与复现数值分列，不混在一起；
- 复现数值必须来自日志/指标文件；
- 没跑的内容不写，或明确标注“未运行”。
