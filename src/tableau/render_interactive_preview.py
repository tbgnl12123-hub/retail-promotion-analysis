from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "tableau" / "data"
OUTPUT = ROOT / "tableau" / "interactive_preview.html"


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA_DIR / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def as_float_rows(rows: list[dict[str, str]], fields: list[str]) -> list[dict[str, object]]:
    converted: list[dict[str, object]] = []
    for row in rows:
        item: dict[str, object] = dict(row)
        for field in fields:
            if field in item and item[field] not in ("", None):
                item[field] = float(str(item[field]))
        converted.append(item)
    return converted


def build_payload() -> dict[str, object]:
    kpi = as_float_rows(
        read_csv("kpi_summary.csv"),
        ["total_rows", "total_revenue", "total_sales_qty", "promotion_revenue_share", "low_stock_rate"],
    )[0]
    monthly = as_float_rows(
        read_csv("monthly_trend.csv"),
        ["rows", "revenue", "sales_qty", "avg_selling_price", "low_stock_days", "low_stock_rate"],
    )
    promotion = as_float_rows(
        read_csv("promotion_effectiveness.csv"),
        ["rows", "revenue", "sales_qty", "avg_daily_revenue", "avg_selling_price", "low_stock_days", "low_stock_rate"],
    )
    diagnosis = as_float_rows(
        read_csv("category_store_diagnosis.csv"),
        ["rows", "revenue", "sales_qty", "avg_selling_price", "low_stock_days", "low_stock_rate"],
    )
    recommendations = as_float_rows(
        read_csv("recommendation_matrix.csv"),
        ["revenue", "sales_qty", "low_stock_rate", "priority_score"],
    )
    return {
        "kpi": kpi,
        "monthly": monthly,
        "promotion": promotion,
        "diagnosis": diagnosis,
        "recommendations": recommendations,
    }


def render_html(payload: dict[str, object]) -> str:
    payload_json = json.dumps(payload, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>新零售促销分析 - Tableau 交互预览</title>
  <style>
    :root {{
      --bg: #f6f8fb;
      --panel: #ffffff;
      --ink: #172033;
      --muted: #667085;
      --line: #d9e0ea;
      --blue: #2563eb;
      --teal: #0f9f8f;
      --slate: #64748b;
      --orange: #f97316;
      --green: #18a058;
      --shadow: 0 16px 38px rgba(23, 32, 51, .08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
    }}
    .shell {{ max-width: 1360px; margin: 0 auto; padding: 22px 28px 34px; }}
    header {{ display: flex; justify-content: space-between; gap: 24px; align-items: flex-start; margin-bottom: 16px; }}
    h1 {{ margin: 0; font-size: 25px; letter-spacing: 0; }}
    .sub {{ margin-top: 7px; color: var(--muted); font-size: 13px; }}
    .badge {{ padding: 7px 11px; border: 1px solid var(--line); border-radius: 6px; background: var(--panel); color: var(--muted); font-size: 12px; }}
    .tabs {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0 14px; }}
    button, select {{
      border: 1px solid var(--line);
      background: var(--panel);
      color: var(--ink);
      border-radius: 6px;
      min-height: 34px;
      padding: 0 11px;
      font: inherit;
      font-size: 13px;
    }}
    button {{ cursor: pointer; }}
    button.active {{ background: var(--ink); color: #fff; border-color: var(--ink); }}
    .filters {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }}
    .filters label {{ display: grid; gap: 4px; font-size: 11px; color: var(--muted); }}
    .grid {{ display: grid; grid-template-columns: repeat(12, 1fr); gap: 14px; }}
    .card {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
      padding: 14px;
      min-width: 0;
    }}
    .kpi {{ grid-column: span 3; min-height: 112px; position: relative; overflow: hidden; }}
    .kpi::before {{ content: ""; position: absolute; left: 0; top: 0; width: 5px; height: 100%; background: var(--accent, var(--blue)); }}
    .kpi .label {{ color: var(--muted); font-size: 12px; margin-bottom: 12px; padding-left: 5px; }}
    .kpi .value {{ font-weight: 750; font-size: 26px; padding-left: 5px; }}
    .kpi .note {{ color: var(--muted); font-size: 11px; margin-top: 11px; padding-left: 5px; }}
    .span-4 {{ grid-column: span 4; }}
    .span-5 {{ grid-column: span 5; }}
    .span-6 {{ grid-column: span 6; }}
    .span-7 {{ grid-column: span 7; }}
    .span-8 {{ grid-column: span 8; }}
    .span-12 {{ grid-column: span 12; }}
    .title {{ font-size: 15px; font-weight: 700; margin: 0 0 8px; }}
    .hint {{ color: var(--muted); font-size: 12px; margin: 0 0 10px; }}
    svg {{ width: 100%; height: 330px; display: block; }}
    .short svg {{ height: 250px; }}
    .axis {{ stroke: var(--line); stroke-width: 1; }}
    .tick {{ fill: var(--muted); font-size: 10px; }}
    .tooltip {{
      position: fixed;
      pointer-events: none;
      background: #101828;
      color: #fff;
      border-radius: 6px;
      padding: 8px 9px;
      font-size: 12px;
      line-height: 1.45;
      opacity: 0;
      transform: translate(-50%, -120%);
      transition: opacity .12s ease;
      z-index: 10;
      max-width: 260px;
    }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    th, td {{ border-bottom: 1px solid var(--line); padding: 9px 8px; text-align: left; }}
    th {{ color: var(--muted); font-weight: 650; background: #f8fafc; }}
    tr:hover td {{ background: #f9fbff; }}
    .pill {{ display: inline-flex; align-items: center; border-radius: 999px; padding: 3px 8px; font-size: 11px; background: #edf7f5; color: #08776d; }}
    .note-card {{ border-left: 5px solid var(--teal); color: var(--muted); line-height: 1.7; }}
    @media (max-width: 900px) {{
      .shell {{ padding: 18px; }}
      header {{ display: block; }}
      .kpi, .span-4, .span-5, .span-6, .span-7, .span-8 {{ grid-column: span 12; }}
      svg {{ height: 280px; }}
    }}
  </style>
</head>
<body>
  <div class="shell">
    <header>
      <div>
        <h1>新零售促销有效性与经营优化分析</h1>
        <div class="sub">Tableau Public 搭建前的交互预览：筛选、点击联动、Tooltip 与建议闭环均按最终看板设计。</div>
      </div>
      <div class="badge">数据：PySpark 清洗后的聚合 CSV · 19,454,838 行原始销售记录</div>
    </header>

    <nav class="tabs">
      <button data-tab="overview" class="active">经营总览</button>
      <button data-tab="promotion">促销效果</button>
      <button data-tab="diagnosis">商品与门店诊断</button>
      <button data-tab="recommendation">经营建议</button>
    </nav>

    <section class="filters">
      <label>促销状态<select id="promoStatus"><option value="all">全部</option><option value="True">促销</option><option value="False">非促销</option></select></label>
      <label>品类<select id="category"></select></label>
      <label>促销类型<select id="promoType"></select></label>
      <label>门店类型<select id="storeType"></select></label>
      <label>建议动作<select id="action"></select></label>
    </section>

    <main id="app"></main>
  </div>
  <div id="tip" class="tooltip"></div>

  <script>
    const DATA = {payload_json};
    const state = {{ tab: "overview", promoStatus: "all", category: "all", promoType: "all", storeType: "all", action: "all" }};
    const C = {{ blue:"#2563eb", teal:"#0f9f8f", slate:"#64748b", orange:"#f97316", green:"#18a058", line:"#d9e0ea", ink:"#172033", muted:"#667085" }};

    const fmtMoney = v => Math.abs(v) >= 1e7 ? (v/1e6).toFixed(1)+"M" : Math.abs(v) >= 1e4 ? (v/1e4).toFixed(1)+"万" : Math.round(v).toLocaleString();
    const fmtPct = v => (v * 100).toFixed(1) + "%";
    const uniq = (arr, key) => ["all", ...Array.from(new Set(arr.map(d => d[key]).filter(Boolean))).sort()];
    const label = v => v === "all" ? "全部" : v;
    const tip = document.querySelector("#tip");

    function showTip(html, ev) {{ tip.innerHTML = html; tip.style.left = ev.clientX + "px"; tip.style.top = ev.clientY + "px"; tip.style.opacity = 1; }}
    function hideTip() {{ tip.style.opacity = 0; }}
    function setOptions(id, values) {{
      const el = document.querySelector("#" + id);
      el.innerHTML = values.map(v => `<option value="${{v}}">${{label(v)}}</option>`).join("");
      el.value = state[id] || "all";
    }}
    function initControls() {{
      setOptions("category", uniq([...DATA.promotion, ...DATA.diagnosis], "category"));
      setOptions("promoType", uniq(DATA.promotion, "promo_type"));
      setOptions("storeType", uniq(DATA.diagnosis, "store_type"));
      setOptions("action", uniq(DATA.recommendations, "recommended_action"));
      ["promoStatus", "category", "promoType", "storeType", "action"].forEach(id => {{
        document.querySelector("#" + id).addEventListener("change", e => {{ state[id] = e.target.value; render(); }});
      }});
      document.querySelectorAll(".tabs button").forEach(btn => btn.addEventListener("click", () => {{
        state.tab = btn.dataset.tab;
        document.querySelectorAll(".tabs button").forEach(b => b.classList.toggle("active", b.dataset.tab === state.tab));
        render();
      }}));
    }}
    function svgWrap(inner, viewBox="0 0 760 330") {{ return `<svg viewBox="${{viewBox}}" role="img">${{inner}}</svg>`; }}
    function scale(v, min, max, a, b) {{ return max === min ? (a+b)/2 : a + (v-min) * (b-a) / (max-min); }}
    function gridLine(y, label) {{ return `<line class="axis" x1="48" y1="${{y}}" x2="736" y2="${{y}}"/><text class="tick" x="10" y="${{y+4}}">${{label}}</text>`; }}

    function kpis() {{
      const k = DATA.kpi;
      return `
        <div class="card kpi" style="--accent:${{C.blue}}"><div class="label">总销售额</div><div class="value">${{fmtMoney(k.total_revenue)}}</div><div class="note">销售额 = 销量 x 售价</div></div>
        <div class="card kpi" style="--accent:${{C.slate}}"><div class="label">总销量</div><div class="value">${{fmtMoney(k.total_sales_qty)}}</div><div class="note">覆盖 2017-2019 月度数据</div></div>
        <div class="card kpi" style="--accent:${{C.teal}}"><div class="label">促销销售额占比</div><div class="value">${{fmtPct(k.promotion_revenue_share)}}</div><div class="note">基于 promo_bin / discount 证据</div></div>
        <div class="card kpi" style="--accent:${{C.orange}}"><div class="label">低库存率</div><div class="value">${{fmtPct(k.low_stock_rate)}}</div><div class="note">库存风险影响促销兑现</div></div>`;
    }}

    function lineChart(rows) {{
      const months = Array.from(new Set(rows.map(d => d.month_start))).sort();
      const by = Object.fromEntries(months.map(m => [m, {{True:0, False:0}}]));
      rows.forEach(d => by[d.month_start][d.is_promo] += d.revenue);
      const vals = months.flatMap(m => [by[m].True, by[m].False]);
      const max = Math.max(...vals) * 1.08;
      const x = i => scale(i, 0, months.length - 1, 52, 730);
      const y = v => scale(v, 0, max, 290, 25);
      const path = flag => months.map((m, i) => `${{i ? "L" : "M"}}${{x(i).toFixed(1)}},${{y(by[m][flag]).toFixed(1)}}`).join(" ");
      const marks = months.map((m, i) => `<circle cx="${{x(i)}}" cy="${{y(by[m].True)}}" r="5" fill="${{C.teal}}" data-tip="${{m}}<br>促销销售额：${{fmtMoney(by[m].True)}}"/>`).join("");
      return svgWrap(`
        ${{[0,.25,.5,.75,1].map(p => gridLine(scale(p,0,1,290,25), fmtMoney(max*(1-p)))).join("")}}
        <path d="${{path("False")}}" fill="none" stroke="${{C.slate}}" stroke-width="4"/>
        <path d="${{path("True")}}" fill="none" stroke="${{C.teal}}" stroke-width="4"/>
        ${{marks}}
        <text x="52" y="318" class="tick">${{months[0]}}</text><text x="650" y="318" class="tick">${{months[months.length-1]}}</text>
        <text x="570" y="32" fill="${{C.muted}}" font-size="12">点击月份联动 KPI 与占比</text>`);
    }}

    function barChart(rows, key="promo_type") {{
      const grouped = {{}};
      rows.forEach(d => {{ const k = key === "combo" ? `${{d.category}}-${{d.promo_type}}` : d[key]; grouped[k] = (grouped[k] || 0) + d.revenue; }});
      const items = Object.entries(grouped).filter(([k]) => k !== "none").sort((a,b) => b[1]-a[1]).slice(0,10);
      const max = Math.max(...items.map(d => d[1]), 1);
      return svgWrap(items.map(([name, value], i) => {{
        const y = 26 + i * 28, w = scale(value, 0, max, 0, 500);
        return `<text x="10" y="${{y+15}}" font-size="11" fill="${{C.muted}}">${{name}}</text>
          <rect x="155" y="${{y}}" width="${{w}}" height="18" rx="3" fill="${{C.teal}}" data-promo="${{name}}" data-tip="${{name}}<br>销售额：${{fmtMoney(value)}}"/>
          <text x="${{165+w}}" y="${{y+14}}" font-size="11" fill="${{C.ink}}">${{fmtMoney(value)}}</text>`;
      }}).join(""));
    }}

    function heatmap(rows) {{
      const cats = Array.from(new Set(rows.map(d => d.category))).sort();
      const types = Array.from(new Set(rows.map(d => d.promo_type).filter(d => d !== "none"))).sort();
      const max = Math.max(...rows.map(d => d.revenue), 1);
      const cells = [];
      cats.forEach((cat, r) => types.forEach((type, c) => {{
        const hit = rows.find(d => d.category === cat && d.promo_type === type);
        const v = hit ? hit.revenue : 0;
        const alpha = .12 + .82 * (v / max);
        cells.push(`<rect x="${{110+c*70}}" y="${{42+r*42}}" width="58" height="30" rx="4" fill="${{C.blue}}" opacity="${{alpha}}" data-cat="${{cat}}" data-type="${{type}}" data-tip="${{cat}} / ${{type}}<br>销售额：${{fmtMoney(v)}}"/>
          <text x="${{139+c*70}}" y="${{62+r*42}}" text-anchor="middle" font-size="10" fill="${{v/max > .45 ? "#fff" : C.ink}}">${{v ? fmtMoney(v) : "-"}}</text>`);
      }}));
      return svgWrap(`
        ${{types.map((t,i)=>`<text x="${{139+i*70}}" y="28" class="tick" text-anchor="middle">${{t}}</text>`).join("")}}
        ${{cats.map((c,i)=>`<text x="76" y="${{63+i*42}}" class="tick" text-anchor="end">${{c}}</text>`).join("")}}
        ${{cells.join("")}}`);
    }}

    function scatter(rows, mode="risk") {{
      const maxRev = Math.max(...rows.map(d => d.revenue), 1);
      const maxQty = Math.max(...rows.map(d => d.sales_qty), 1);
      const items = rows.map(d => {{
        const x = scale(d.revenue, 0, maxRev, 58, 720);
        const y = scale(d.low_stock_rate, 0, 1, 288, 28);
        const r = scale(d.sales_qty, 0, maxQty, 5, 22);
        const color = mode === "action" ? (d.recommended_action === "优先投入" ? C.teal : d.recommended_action === "谨慎投放" ? C.orange : C.slate) : C.orange;
        return `<circle cx="${{x}}" cy="${{y}}" r="${{r}}" fill="${{color}}" opacity=".72" data-tip="${{d.category}} / ${{d.store_type || d.promo_type}}<br>销售额：${{fmtMoney(d.revenue)}}<br>低库存率：${{fmtPct(d.low_stock_rate)}}${{d.recommended_action ? "<br>建议：" + d.recommended_action : ""}}"/>`;
      }}).join("");
      return svgWrap(`
        ${{[0,.25,.5,.75,1].map(p => gridLine(scale(p,0,1,288,28), fmtPct(1-p))).join("")}}
        <line class="axis" x1="58" y1="288" x2="730" y2="288"/>
        ${{items}}
        <text x="54" y="318" class="tick">销售额低</text><text x="672" y="318" class="tick">销售额高</text>`);
    }}

    function tableRows(rows) {{
      return `<table><thead><tr><th>品类</th><th>门店</th><th>销售额</th><th>低库存率</th><th>优先级</th><th>建议</th></tr></thead><tbody>${{rows.slice(0,12).map(d => `
        <tr><td>${{d.category}}</td><td>${{d.store_type}}</td><td>${{fmtMoney(d.revenue)}}</td><td>${{fmtPct(d.low_stock_rate)}}</td><td>${{d.priority_score.toFixed(2)}}</td><td><span class="pill">${{d.recommended_action}}</span></td></tr>`).join("")}}</tbody></table>`;
    }}

    function filteredPromotion() {{
      return DATA.promotion.filter(d => (state.category === "all" || d.category === state.category) && (state.promoType === "all" || d.promo_type === state.promoType));
    }}
    function filteredDiagnosis() {{
      return DATA.diagnosis.filter(d => (state.category === "all" || d.category === state.category) && (state.storeType === "all" || d.store_type === state.storeType) && (state.promoStatus === "all" || d.is_promo === state.promoStatus));
    }}
    function filteredReco() {{
      return DATA.recommendations.filter(d => (state.category === "all" || d.category === state.category) && (state.storeType === "all" || d.store_type === state.storeType) && (state.action === "all" || d.recommended_action === state.action));
    }}

    function overview() {{
      const rows = DATA.monthly.filter(d => state.promoStatus === "all" || d.is_promo === state.promoStatus);
      return `<section class="grid">${{kpis()}}
        <div class="card span-8"><p class="title">月度销售额趋势</p><p class="hint">促销与非促销对比，点击点位可作为 Tableau 中 Dashboard Action 的来源。</p>${{lineChart(rows)}}</div>
        <div class="card span-4 short"><p class="title">分析结论</p><p class="hint">促销销售额占比约 26.1%，但低库存率约 55.1%。促销策略需要与备货协同，避免高需求被库存约束削弱。</p>${{scatter(DATA.recommendations, "action")}}</div>
      </section>`;
    }}
    function promotion() {{
      const rows = filteredPromotion();
      return `<section class="grid">
        <div class="card span-5"><p class="title">促销类型销售额 Top 10</p><p class="hint">点击条形可把促销类型带入全局筛选。</p>${{barChart(rows)}}</div>
        <div class="card span-7"><p class="title">品类 x 促销类型热力图</p><p class="hint">用收入深浅识别高贡献组合。</p>${{heatmap(rows.filter(d => d.promo_type !== "none"))}}</div>
        <div class="card span-12 short"><p class="title">低库存率解释</p>${{scatter(rows.filter(d => d.promo_type !== "none"))}}</div>
      </section>`;
    }}
    function diagnosis() {{
      const rows = filteredDiagnosis();
      return `<section class="grid">
        <div class="card span-7"><p class="title">商品与门店组合风险</p><p class="hint">横轴销售额，纵轴低库存率，气泡大小表示销量。</p>${{scatter(rows)}}</div>
        <div class="card span-5"><p class="title">组合收入 Top 10</p>${{barChart(rows.map(d => ({{...d, promo_type:d.store_type}})), "combo")}}</div>
        <div class="card span-12 note-card">点击高销售且低库存率偏高的组合时，最终 Tableau 看板应联动右侧明细表；面试讲解重点是把“促销效果”转译为“补货与投放优先级”。</div>
      </section>`;
    }}
    function recommendation() {{
      const rows = filteredReco().sort((a,b) => b.priority_score - a.priority_score);
      return `<section class="grid">
        <div class="card span-6"><p class="title">经营建议优先级矩阵</p><p class="hint">颜色代表建议动作，点击气泡后联动建议表。</p>${{scatter(rows, "action")}}</div>
        <div class="card span-6"><p class="title">Top 建议表</p>${{tableRows(rows)}}</div>
        <div class="card span-12 note-card">建议口径：优先投入 = 销售贡献高且库存风险可控；观察优化 = 收入较高但风险或效率需复盘；谨慎投放 = 低库存风险过高，促销前应先联动备货。</div>
      </section>`;
    }}
    function render() {{
      const app = document.querySelector("#app");
      app.innerHTML = state.tab === "overview" ? overview() : state.tab === "promotion" ? promotion() : state.tab === "diagnosis" ? diagnosis() : recommendation();
      app.querySelectorAll("[data-tip]").forEach(el => {{
        el.addEventListener("mousemove", e => showTip(el.dataset.tip, e));
        el.addEventListener("mouseleave", hideTip);
        el.addEventListener("click", () => {{
          if (el.dataset.cat) {{ state.category = el.dataset.cat; document.querySelector("#category").value = state.category; }}
          if (el.dataset.type) {{ state.promoType = el.dataset.type; document.querySelector("#promoType").value = state.promoType; }}
          render();
        }});
      }});
    }}
    initControls();
    render();
  </script>
</body>
</html>
"""


def main() -> None:
    OUTPUT.write_text(render_html(build_payload()), encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
