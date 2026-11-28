# paper-reproduction-skill

一个面向深度学习论文复现的通用技能：从一个论文/代码仓库链接出发，按时间预算完成仓库审计、环境/数据准备、基线训练、指标与定性结果、对比实验、代码讲解、审稿/创新点分析，并持续更新一个 HTML 论文知识库。

> 仓库：https://github.com/realnicole/paper-reproduction-skill
> 适配：Claude Code / 支持 `SKILL.md` 的 Agent 运行时；也可作为纯方法论文档使用。

## 它能做什么（C1–C7）

| 编号 | 能力 | 在哪里 |
|---|---|---|
| C1 | 先问时间预算，再决定复现深度；自动完成仓库审计、环境/数据、训练、测试 | `SKILL.md` 第 2–7 节 |
| C2 | 论文基本情况、模块设计（到文件/函数/行）、定性结果图 | `SKILL.md` 第 8 节；`templates/results_report.md` |
| C3 | 创新点、局限性、审稿意见、基于 419–424 的新 idea 启发 | `SKILL.md` 第 8 节；`docs/论文图片理解.md`；`templates/review.md`、`innovation.md` |
| C4 | HTML 汇总网站，每次复现追加条目并重建 | `site/`；`scripts/build_site.py`；`templates/site_entry.json` |
| C5 | 全局红线硬编码：不改核心代码、先问再动、证据可追溯、不防御、批判性 | `SKILL.md` 第 1 节；`docs/复现检查清单.md` |
| C6 | 产物分类归档：环境、日志、结果、指标、代码讲解、审稿、创新点 | `scripts/init_repro.py`；`SKILL.md` 第 10 节 |
| C7 | 复现结束后主动询问是否生成组会 PPT | `SKILL.md` 第 11 节；`templates/ppt_outline.md` |

## 安装

把整个目录复制到 Claude Code 的技能目录：

```bash
# Windows PowerShell / Git Bash 均可
cp -r "d:/8 课题组/paper-reproduction-skill" ~/.claude/skills/paper-reproduction
```

或者让 Claude 直接读取本目录的 `SKILL.md`：

> 读取 `d:/8 课题组/paper-reproduction-skill/SKILL.md`，按其中的流程复现这篇论文：<链接>

## 最小使用示例

```text
读取 paper-reproduction-skill/SKILL.md。
论文/仓库：https://github.com/...
我每天能投入 6 小时，GPU 是 RTX 5080 16GB，数据在 D:/...。
先问我时间预算，再开始。
```

技能会先问你：

- 仅推理/冒烟（2–4 小时）
- 完整训练（1–3 天）
- 完整复现 + 对比/消融（1–2 周）

然后按 `repro/<paper-slug>/` 归档，最后更新 `site/index.html`。

## 产物结构

```text
repro/<paper-slug>/
  00_meta/meta.json
  01_repo_audit/repo_audit.md
  02_env/env.md
  03_data/data.md
  04_logs/run_log.md, change_log.md
  05_metrics/metrics.csv
  06_results/            # 结果图、分类图、checkpoint
  07_code_guide/code_guide.md
  08_review/review.md
  09_innovation/innovation.md
  10_report/results_report.md
  11_site/site_entry.json
  12_ppt/ppt_outline.md
```

## HTML 知识库

打开 `site/index.html` 即可（纯静态、无需服务器）。内容来自 `site/papers.json`：

```bash
python scripts/build_site.py
```

每次复现后，按 `templates/site_entry.json` 追加一条 JSON，运行上面的命令即可更新；搜索框和标签筛选是前端完成的。

## 配套文档

- `docs/技能使用手册.md`：7 个科研辅助技能的用途、触发话术、组合流水线；7/7 已下载。第 7 个是 `boomsystel-code/openclaw-workspace` 的 `skills/arxiv`（已复制到 `skills/arxiv`；注意拼写是 `boomsystel`，不是 `boomsystem`）。
- `docs/论文图片理解.md`：课题组 5 张写作/实验讲座截图的理解与用法；其中 420 实际是实验设计清单，不是模块图。
- `docs/技能说明.md`：C1–C7 的详细说明、触发方式、输出。
- `docs/复现检查清单.md`：交付前逐项核对。

## 红线

- 不改论文核心代码（模型/损失/训练/数据处理）；只允许换输入/超参数并记录。
- 不做不可逆操作；先问再动。
- 所有结论有日志/指标/图/命令依据；未运行就写“未运行”。
- 不编造引用、指标、曲线；不把论文数值和复现数值混在一起。
- 不防御、不甩锅；有问题直接说。

## 许可证

本仓库的文档/模板/脚本采用 MIT。`docs/技能使用手册.md` 中提到的第三方技能各自许可证不同（Supervisor CC BY-NC-SA 4.0、figures4papers CC BY-NC 4.0、PaperBanana Apache-2.0、paper-orchestra Apache-2.0、AI-research-SKILLs MIT），使用前请逐项确认。
