# HTML knowledge base

默认 **空**：公开仓库不包含任何复现结论或结果图，避免泄露未发表工作。

## 添加论文
1. 编辑 `papers.json`（schema 见 `templates/site_entry.json`；`papers.example.json` 是合成格式示例）。
2. 把图放到 `site/figures/`，JSON 用相对路径 `figures/xxx.png`。
3. `python scripts/build_site.py`。
4. 打开 `index.html`。

## 规则
- 论文数值 vs 复现数值分列；每个数字有 source。
- 未发表结论/图默认不进公开仓库；需要公开时先脱敏/征得同意。
- 没有跑的内容不写，或明确“未运行”。
