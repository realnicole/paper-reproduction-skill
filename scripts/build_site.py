#!/usr/bin/env python3
"""Build a self-contained HTML knowledge site from site/papers.json."""
from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = SITE / "papers.json"
OUT = SITE / "index.html"


def esc(x) -> str:
    return html.escape(str(x), quote=True)


def ul(items) -> str:
    items = items or []
    if not items:
        return "<p class='muted'>未记录</p>"
    return "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>"


def metrics_table(metrics) -> str:
    metrics = metrics or []
    if not metrics:
        return "<p class='muted'>未记录</p>"
    rows = []
    for m in metrics:
        rows.append(
            "<tr><td><b>%s</b></td><td>%s</td><td class='repro'>%s</td><td>%s</td></tr>"
            % (esc(m.get("name", "")), esc(m.get("paper", "")), esc(m.get("repro", "")), esc(m.get("note", "")))
        )
    return (
        "<table class='metrics'><thead><tr><th>指标</th><th>论文</th><th>复现</th><th>说明</th></tr></thead>"
        "<tbody>" + "".join(rows) + "</tbody></table>"
    )


def figures(figs) -> str:
    figs = figs or []
    out = []
    for f in figs:
        src = f.get("src", "")
        cap = f.get("caption", "")
        path = SITE / src
        if src and path.exists():
            out.append(
                "<figure><img src='%s' alt='%s' loading='lazy'><figcaption>%s</figcaption></figure>"
                % (esc(src), esc(cap), esc(cap))
            )
        else:
            out.append("<p class='muted'>[缺图] %s：%s</p>" % (esc(src), esc(cap)))
    return "<div class='figures'>" + "".join(out) + "</div>" if out else "<p class='muted'>未记录</p>"


def card(p) -> str:
    status = p.get("status", "")
    search = " ".join(str(p.get(k, "")) for k in ("title", "task", "method", "venue", "status")) + " " + " ".join(p.get("innovations", []))
    return f"""
    <article class="card" data-search="{esc(search.lower())}">
      <div class="card-head">
        <h2>{esc(p.get('title', ''))}</h2>
        <div class="meta">{esc(p.get('venue', ''))} {esc(p.get('year', ''))} · <span class="badge">{esc(status)}</span></div>
      </div>
      <p class="task"><b>任务：</b>{esc(p.get('task', ''))}</p>
      <p><b>方法：</b>{esc(p.get('method', ''))}</p>
      <p class="muted"><b>数据：</b>{esc('；'.join(p.get('datasets', [])))}</p>
      <h3>指标：论文 vs 复现</h3>
      {metrics_table(p.get('metrics'))}
      <div class="two-col">
        <section><h3>创新点</h3>{ul(p.get('innovations'))}</section>
        <section><h3>不足/局限</h3>{ul(p.get('limitations'))}</section>
      </div>
      <section><h3>研究逻辑</h3>{ul(p.get('logic'))}</section>
      <section><h3>与其他论文的联系</h3>{ul(p.get('connections'))}</section>
      <section><h3>该领域可进一步发展的方向</h3>{ul(p.get('future'))}</section>
      <h3>复现结果图</h3>
      {figures(p.get('figures'))}
    </article>
    """


def main() -> int:
    SITE.mkdir(parents=True, exist_ok=True)
    papers = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []
    cards = "\n".join(card(p) for p in papers)
    n = len(papers)
    generated = dt.date.today().isoformat()
    def _list(x):
        if isinstance(x, list):
            return x
        return [x] if x else []
    def _seed_count(x):
        if isinstance(x, int):
            return x
        return len(x) if isinstance(x, list) else 0
    datasets = sorted({d for p in papers for d in _list(p.get("datasets"))})
    seed_counts = [_seed_count(p.get("seeds")) for p in papers]
    max_seeds = max(seed_counts) if seed_counts else 0
    seed_text = str(max_seeds) if max_seeds else "—"
    dataset_text = str(len(datasets)) if datasets else "—"
    empty = "" if cards else (
        "<div class='method'><h2>暂无论文</h2>"
        "<p class='muted'>默认不包含任何案例，避免把未发表复现结论带进公开仓库。"
        "按 <code>site/README.md</code> 添加；格式示例见 <code>examples/worked-example/site_entry.json</code>。</p></div>"
    )

    css = """
    :root{--ink:#1f2937;--muted:#6b7280;--line:#e5e7eb;--bg:#f6f8fb;--card:#fff;--blue:#1d4ed8;--blue2:#dbeafe;--green:#047857;--red:#b91c1c}
    *{box-sizing:border-box}
    body{margin:0;font-family:"Microsoft YaHei","PingFang SC",system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:var(--bg);line-height:1.65}
    a{color:var(--blue)}
    .wrap{max-width:1120px;margin:0 auto;padding:0 20px}
    .hero{background:linear-gradient(135deg,#0f172a,#1e3a8a);color:#fff;padding:56px 0 40px}
    .hero h1{margin:0 0 8px;font-size:34px;letter-spacing:.5px}
    .hero p{margin:0;color:#c7d2fe;max-width:850px}
    .stat{display:flex;gap:28px;flex-wrap:wrap;margin-top:24px}
    .stat div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:10px;padding:10px 16px;font-size:13px}
    .stat b{display:block;font-size:20px;color:#fff}
    .toolbar{display:flex;gap:12px;align-items:center;margin:26px 0 8px;flex-wrap:wrap}
    .toolbar input{flex:1;min-width:240px;padding:11px 14px;border:1px solid var(--line);border-radius:10px;font-size:15px;background:#fff}
    .toolbar span{color:var(--muted);font-size:13px}
    .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:24px 26px;margin:22px 0;box-shadow:0 1px 2px rgba(0,0,0,.03)}
    .card-head{display:flex;justify-content:space-between;gap:18px;align-items:flex-start;flex-wrap:wrap}
    .card h2{margin:0;font-size:22px;max-width:820px}
    .meta{color:var(--muted);font-size:13px;white-space:nowrap}
    .badge{background:var(--blue2);color:#1e40af;border-radius:999px;padding:2px 8px;font-size:12px}
    .task{background:#f8fafc;border-left:4px solid var(--blue);padding:10px 12px;border-radius:6px}
    .muted{color:var(--muted)}
    h3{font-size:16px;margin:20px 0 8px}
    table.metrics{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0}
    table.metrics th,table.metrics td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
    table.metrics th{background:#f1f5f9}
    td.repro{color:var(--green);font-weight:600}
    .two-col{display:grid;grid-template-columns:1fr 1fr;gap:18px}
    .figures{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}
    .figures figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
    .figures img{width:100%;display:block}
    .figures figcaption{font-size:12px;color:var(--muted);padding:8px 10px}
    .method{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px 24px;margin:26px 0}
    .method-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
    .method-grid div{border:1px solid var(--line);border-radius:10px;padding:12px 14px;background:#fbfdff}
    .workflow{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px 24px;margin:26px 0}
    .workflow ol{margin:0;padding-left:22px}
    footer{color:var(--muted);font-size:13px;padding:30px 0 50px}
    code{background:#f1f5f9;border:1px solid var(--line);border-radius:5px;padding:1px 5px}
    @media(max-width:760px){.two-col{grid-template-columns:1fr}.hero h1{font-size:26px}}
    """

    method = """
    <section class="method">
      <h2>科研方法（来自论文写作/实验设计讲座资料 419–424）</h2>
      <p class="muted">这些是论文写作/实验设计讲座的结论，不是某篇论文的实验数据；复现报告引用时要标明“参考论文写作/实验设计讲座建议”。</p>
      <div class="method-grid">
        <div><b>419 · 四种找 idea 的方式</b><br>问题导向法、打补丁法、启发/借鉴法、反直觉现象驱动法；每种都有“现状→缺陷→本文方案”的句式模板。</div>
        <div><b>420 · 实验设计清单</b><br>实验设置、参数敏感性、定量/定性/消融、t-SNE/注意力/热力图、复杂度、时间分析。<br><span class="muted">注意：420 不是网络模块图，模块设计要从论文/代码提取。</span></div>
        <div><b>422 · 动机做成首页 Figure 1</b><br>让读者一眼看懂“为什么做、怎么做”；示例：MambaHSI 的 Transformer 二次复杂度 vs Mamba 线性复杂度。</div>
        <div><b>423 · 研究要闭环</b><br>摘要声称解决的问题，要用辅助实验（如 t-SNE）证明；示例：PCL 的表示聚类。</div>
        <div><b>424 · 问题—贡献对应</b><br>问题、模块、贡献、实验四列一一对应；示例：微表情识别的 BOFM/WADM。</div>
      </div>
    </section>
    """


    stack = """
    <section class="method">
      <h2>七技能栈（外部，可选）</h2>
      <p class="muted">用 <code>scripts/setup_skills.py</code> 安装；不 vendor 第三方代码；按阶段调用，外部技能不覆盖红线。</p>
      <div class="method-grid">
        <div><b>Supervisor-Skills</b><br>文献、idea 体检、论文逻辑/写作、审稿、Figure 设计。</div>
        <div><b>arxiv</b><br>arXiv 搜索、元数据、PDF 下载；摘要不等于全文证据。</div>
        <div><b>PaperBanana</b><br>方法/动机示意图草稿（位图）；关键文字/箭头人工核对。</div>
        <div><b>figures4papers</b><br>论文级数据图（柱状/折线/热力图/多面板）。</div>
        <div><b>paper-orchestra</b><br>idea + 实验日志 → LaTeX 初稿；引用/数字必须核验。</div>
        <div><b>autoresearch</b><br>只用于新实验，不用于复现；独立分支/容器/GPU。</div>
        <div><b>AI-research-SKILLs</b><br>98 个技能：写作、绘图、Idea、ARA 审计/审稿。</div>
      </div>
    </section>
    """
    patterns = """
    <section class="method">
      <h2>高频复现模式</h2>
      <div class="method-grid">
        <div><b>兼容性</b><br><code>.next()</code>、<code>weights_only</code>：优先运行期 shim，不改源码。</div>
        <div><b>不保存模型</b><br>很多仓库没有 torch.save；工作副本补保存并记录 diff。</div>
        <div><b>数据</b><br>v5/v7.3、keys/orientation、每类计数先对论文。</div>
        <div><b>模型选择</b><br>target-best vs source-val；两者都报，诊断不算基线。</div>
        <div><b>种子</b><br>至少 3 种子，报 mean±std；单次最高不是均值。</div>
        <div><b>证据</b><br>per-class/confusion + metrics.csv source + check_evidence。</div>
      </div>
    </section>
    """
    workflow = """
    <section class="workflow">
      <h2>复现工作流（L0–L4）</h2>
      <p class="muted">复现单位是 claim，不是单一 OA；指标接近 ≠ 结论被复现。每个阶段有 gate，失败要写 partial report。</p>
      <ol>
        <li><b>L0/L1</b>：环境/数据/模型 smoke；主指标在预注册容差内（单次）。</li>
        <li><b>L2</b>：数据/metric/protocol 对齐 + 多 seed + mean±std/CI。</li>
        <li><b>L3</b>：C0/C1 claim + ablation/control + 同协议 baseline + 定性一致。</li>
        <li><b>L4</b>：差异归因树 + 泄漏/公平/统计 + 边界/负结果 + 批判性复盘。</li>
      </ol>
      <p class="muted">主线：P0 intake/contract + claim map → P1 文献定位 → P2 实验设计 → P3 代码审计/代码思考 → P4 基线对齐/数据/metric/泄漏审计 → P5 多 seed 证据 → P6 对比/消融/敏感性 → P7 归因/审稿 → P8 报告/代码讲解/scorecard/site/PPT → P9 clean-room/归档。</p>
    </section>
    """

    page = (
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>论文复现知识库</title><style>" + css + "</style></head><body>"
        "<header class='hero'><div class='wrap'><h1>论文复现知识库</h1>"
        "<p>从论文到可验证结果：创新点、局限、实验方法、研究逻辑、论文之间的联系与可发展方向。"
        "论文数值与复现数值分开标注；复现数值来自日志/指标文件，不编造。</p>"
        "<div class='stat'><div><b>" + str(n) + "</b>已复现论文</div>"
        "<div><b>" + dataset_text + "</b>数据集</div><div><b>" + seed_text + "</b>种子（最多）</div>"
        "<div><b>" + generated + "</b>更新日期</div></div></div></header>"
        "<main class='wrap'><div class='toolbar'><input id='q' placeholder='搜索论文、方法、创新点…（如 brick、对比学习、SDEnet）'>"
        "<span>显示 <b id='count'>" + str(n) + "</b> / " + str(n) + "</span></div>"
        + empty + cards + method + stack + patterns + workflow + "</main>"
        "<footer class='wrap'>由 <code>scripts/build_site.py</code> 从 <code>site/papers.json</code> 生成。"
        "更新：编辑/追加 JSON → <code>python scripts/build_site.py</code>。"
        "论文数值来自论文表；复现数值来自日志/指标文件；未运行的内容不写入。</footer>"
        "<script>"
        "const q=document.getElementById('q'),cards=[...document.querySelectorAll('.card')],count=document.getElementById('count');"
        "q.addEventListener('input',()=>{const v=q.value.trim().toLowerCase();let n=0;cards.forEach(c=>{const hit=!v||c.dataset.search.includes(v);c.style.display=hit?'':'none';if(hit)n++;});count.textContent=n;});"
        "</script></body></html>"
    )
    OUT.write_text(page, encoding="utf-8")
    print(f"[ok] wrote {OUT} ({n} papers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
