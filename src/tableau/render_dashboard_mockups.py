from __future__ import annotations

from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle


TABLEAU_DATA_DIR = Path("tableau/data")
SCREENSHOT_DIR = Path("tableau/screenshots")

COLORS = {
    "bg": "#F7F8FA",
    "card": "#FFFFFF",
    "border": "#E5E7EB",
    "title": "#1F2937",
    "muted": "#6B7280",
    "promo": "#0F9F8F",
    "base": "#64748B",
    "risk": "#F97316",
    "accent": "#2563EB",
    "soft": "#EEF2F7",
}


def configure_font() -> None:
    font_candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
    ]
    for path in font_candidates:
        if Path(path).exists():
            fm.fontManager.addfont(path)
            plt.rcParams["font.family"] = fm.FontProperties(fname=path).get_name()
            break
    plt.rcParams["axes.unicode_minus"] = False


def money(value: float) -> str:
    if abs(value) >= 10_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs(value) >= 10_000:
        return f"{value / 10_000:.1f}万"
    return f"{value:,.0f}"


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def dashboard_canvas(title: str, subtitle: str) -> plt.Figure:
    fig = plt.figure(figsize=(13.66, 7.68), dpi=100, facecolor=COLORS["bg"])
    fig.text(0.035, 0.945, title, fontsize=22, fontweight="bold", color=COLORS["title"])
    fig.text(0.035, 0.912, subtitle, fontsize=10.5, color=COLORS["muted"])
    fig.text(0.965, 0.945, "Retail Promotion Analysis", fontsize=9.5, color=COLORS["muted"], ha="right")
    return fig


def add_panel(fig: plt.Figure, rect: tuple[float, float, float, float], title: str | None = None) -> plt.Axes:
    ax = fig.add_axes(rect, facecolor=COLORS["card"])
    for spine in ax.spines.values():
        spine.set_edgecolor(COLORS["border"])
    ax.tick_params(colors=COLORS["muted"], labelsize=8)
    ax.grid(axis="y", color=COLORS["soft"], linewidth=0.8)
    if title:
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold", color=COLORS["title"], pad=10)
    return ax


def add_kpi(fig: plt.Figure, rect: tuple[float, float, float, float], label: str, value: str, note: str, color: str) -> None:
    ax = fig.add_axes(rect, facecolor=COLORS["card"])
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor(COLORS["border"])
    ax.add_patch(Rectangle((0.0, 0), 0.018, 1, transform=ax.transAxes, color=color, lw=0))
    ax.text(0.08, 0.72, label, fontsize=9.5, color=COLORS["muted"], transform=ax.transAxes)
    ax.text(0.08, 0.37, value, fontsize=20, fontweight="bold", color=COLORS["title"], transform=ax.transAxes)
    ax.text(0.08, 0.16, note, fontsize=8.5, color=COLORS["muted"], transform=ax.transAxes)


def add_filter_strip(fig: plt.Figure, labels: list[str]) -> None:
    ax = fig.add_axes((0.035, 0.845, 0.915, 0.045), facecolor=COLORS["bg"])
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    x = 0.0
    for label in labels:
        width = min(0.12 + len(label) * 0.006, 0.22)
        ax.add_patch(
            Rectangle(
                (x, 0.10),
                width,
                0.80,
                transform=ax.transAxes,
                facecolor=COLORS["card"],
                edgecolor=COLORS["border"],
                linewidth=1,
            )
        )
        ax.text(x + 0.018, 0.52, label, transform=ax.transAxes, va="center", fontsize=8.5, color=COLORS["muted"])
        ax.text(x + width - 0.025, 0.52, "▼", transform=ax.transAxes, va="center", ha="right", fontsize=7.5, color=COLORS["muted"])
        x += width + 0.018


def add_interaction_note(ax: plt.Axes, text: str, xy: tuple[float, float] = (0.03, 0.92)) -> None:
    ax.text(
        xy[0],
        xy[1],
        text,
        transform=ax.transAxes,
        fontsize=8.2,
        color=COLORS["muted"],
        bbox={"boxstyle": "round,pad=0.25", "facecolor": "#F9FAFB", "edgecolor": COLORS["border"]},
    )


def save(fig: plt.Figure, name: str) -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(SCREENSHOT_DIR / name, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_business_overview(kpi: pd.Series, monthly: pd.DataFrame) -> None:
    fig = dashboard_canvas(
        "经营总览",
        "全量处理 19,454,838 条日-店-品销售记录，聚焦促销贡献、趋势变化与库存风险。",
    )
    add_filter_strip(fig, ["月份：全部", "促销状态：全部", "品类：全部", "门店类型：全部"])
    add_kpi(fig, (0.035, 0.705, 0.215, 0.12), "总销售额", money(kpi["total_revenue"]), "销售额口径：sales_qty x selling_price", COLORS["accent"])
    add_kpi(fig, (0.268, 0.705, 0.215, 0.12), "总销量", money(kpi["total_sales_qty"]), "覆盖 2017-2019 月度数据", COLORS["base"])
    add_kpi(fig, (0.501, 0.705, 0.215, 0.12), "促销销售额占比", pct(kpi["promotion_revenue_share"]), "基于 promo_bin / discount 证据", COLORS["promo"])
    add_kpi(fig, (0.734, 0.705, 0.215, 0.12), "低库存率", pct(kpi["low_stock_rate"]), "库存风险影响促销兑现", COLORS["risk"])

    trend = monthly.copy()
    trend["month_start"] = pd.to_datetime(trend["month_start"])
    pivot = trend.pivot_table(index="month_start", columns="is_promo", values="revenue", aggfunc="sum").fillna(0)

    ax = add_panel(fig, (0.035, 0.31, 0.60, 0.36), "月度销售额趋势")
    ax.plot(pivot.index, pivot.get(False, 0), color=COLORS["base"], linewidth=2.6, label="非促销")
    ax.plot(pivot.index, pivot.get(True, 0), color=COLORS["promo"], linewidth=2.8, label="促销")
    ax.fill_between(pivot.index, pivot.get(True, 0), color=COLORS["promo"], alpha=0.08)
    ax.yaxis.set_major_formatter(lambda x, _: money(x))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.set_xlabel("")
    ax.set_ylabel("")
    add_interaction_note(ax, "点击月份 -> 联动 KPI 与占比", (0.62, 0.90))

    ax2 = add_panel(fig, (0.665, 0.31, 0.285, 0.36), "月度促销收入占比")
    share = pivot.get(True, 0) / pivot.sum(axis=1)
    ax2.bar(share.index, share.values, color=COLORS["promo"], alpha=0.86, width=24)
    ax2.axhline(kpi["promotion_revenue_share"], color=COLORS["risk"], linewidth=1.4, linestyle="--")
    ax2.text(0.03, 0.88, f"均值 {pct(kpi['promotion_revenue_share'])}", transform=ax2.transAxes, color=COLORS["risk"], fontsize=9)
    ax2.yaxis.set_major_formatter(lambda x, _: pct(x))
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax2.set_ylim(0, max(share.max() * 1.25, 0.4))
    ax2.set_xlabel("")
    ax2.set_ylabel("")
    add_interaction_note(ax2, "筛选促销状态查看贡献变化", (0.05, 0.78))

    note = fig.add_axes((0.035, 0.12, 0.915, 0.12), facecolor=COLORS["card"])
    note.set_xticks([])
    note.set_yticks([])
    for spine in note.spines.values():
        spine.set_edgecolor(COLORS["border"])
    note.text(0.025, 0.63, "业务结论", fontsize=12, fontweight="bold", color=COLORS["title"], transform=note.transAxes)
    note.text(
        0.025,
        0.30,
        "促销贡献约 26.1%，但低库存率达到 55.1%。面试讲解时应强调：促销效果不能只看销售额，还要同步检查库存约束。",
        fontsize=10,
        color=COLORS["muted"],
        transform=note.transAxes,
    )
    save(fig, "business_overview.png")


def render_promotion_effectiveness(promotion: pd.DataFrame) -> None:
    fig = dashboard_canvas("促销效果", "识别高贡献促销类型，并用低库存率解释促销效果可能被压低的组合。")
    add_filter_strip(fig, ["品类：全部", "促销类型：全部", "库存风险：全部"])
    promo_only = promotion[promotion["promo_type"] != "none"].nlargest(10, "revenue").copy()

    ax = add_panel(fig, (0.065, 0.18, 0.39, 0.64), "促销类型销售额 Top 10")
    labels = promo_only["category"] + " - " + promo_only["promo_type"]
    y = np.arange(len(labels))
    ax.barh(y, promo_only["revenue"], color=COLORS["promo"])
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(lambda x, _: money(x))
    ax.set_xlabel("")
    add_interaction_note(ax, "点击条形 -> 联动右侧图表", (0.50, 0.93))

    heat = promotion[promotion["promo_type"] != "none"].pivot_table(index="category", columns="promo_type", values="revenue", aggfunc="sum").fillna(0)
    ax2 = add_panel(fig, (0.49, 0.43, 0.46, 0.39), "品类 x 促销类型收入热力图")
    image = ax2.imshow(heat.values, cmap="YlGnBu", aspect="auto")
    ax2.set_xticks(np.arange(len(heat.columns)))
    ax2.set_xticklabels(heat.columns, rotation=35, ha="right", fontsize=8)
    ax2.set_yticks(np.arange(len(heat.index)))
    ax2.set_yticklabels(heat.index, fontsize=9)
    fig.colorbar(image, ax=ax2, fraction=0.035, pad=0.02).ax.tick_params(labelsize=8, colors=COLORS["muted"])
    add_interaction_note(ax2, "点击热力格 -> 过滤库存风险", (0.43, 0.91))

    ax3 = add_panel(fig, (0.49, 0.18, 0.46, 0.18), "库存风险解释")
    risky = promotion[promotion["promo_type"] != "none"].nlargest(8, "low_stock_rate")
    ax3.scatter(risky["revenue"], risky["low_stock_rate"], s=np.clip(risky["sales_qty"] / 350, 30, 240), color=COLORS["risk"], alpha=0.72)
    for _, row in risky.head(4).iterrows():
        ax3.text(row["revenue"], row["low_stock_rate"], f"{row['category']}-{row['promo_type']}", fontsize=8, color=COLORS["title"])
    ax3.xaxis.set_major_formatter(lambda x, _: money(x))
    ax3.yaxis.set_major_formatter(lambda x, _: pct(x))
    ax3.set_xlabel("销售额", fontsize=8, color=COLORS["muted"])
    ax3.set_ylabel("低库存率", fontsize=8, color=COLORS["muted"])
    save(fig, "promotion_effectiveness.png")


def render_product_store_diagnosis(category_store: pd.DataFrame) -> None:
    fig = dashboard_canvas("商品与门店诊断", "从品类、门店类型和促销状态定位高价值组合与库存风险。")
    add_filter_strip(fig, ["品类：全部", "门店类型：全部", "促销状态：全部"])
    matrix = category_store.pivot_table(index="category", columns="store_type", values="revenue", aggfunc="sum").fillna(0)

    ax = add_panel(fig, (0.035, 0.22, 0.47, 0.58), "品类 x 门店类型销售矩阵")
    image = ax.imshow(matrix.values, cmap="Blues", aspect="auto")
    ax.set_xticks(np.arange(len(matrix.columns)))
    ax.set_xticklabels(matrix.columns, fontsize=9)
    ax.set_yticks(np.arange(len(matrix.index)))
    ax.set_yticklabels(matrix.index, fontsize=9)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            value = matrix.iloc[i, j]
            text_color = COLORS["card"] if value >= matrix.values.max() * 0.55 else COLORS["title"]
            ax.text(j, i, money(value), ha="center", va="center", fontsize=8, color=text_color)
    fig.colorbar(image, ax=ax, fraction=0.035, pad=0.02).ax.tick_params(labelsize=8, colors=COLORS["muted"])
    add_interaction_note(ax, "点击矩阵格 -> 联动右侧对比", (0.53, 0.93))

    comparison = category_store.groupby(["category", "is_promo"], as_index=False)["revenue"].sum()
    pivot = comparison.pivot_table(index="category", columns="is_promo", values="revenue", aggfunc="sum").fillna(0).sort_values(True, ascending=False)
    ax2 = add_panel(fig, (0.58, 0.48, 0.37, 0.32), "促销 / 非促销品类对比")
    x = np.arange(len(pivot.index))
    ax2.bar(x - 0.18, pivot.get(False, 0), width=0.36, color=COLORS["base"], label="非促销")
    ax2.bar(x + 0.18, pivot.get(True, 0), width=0.36, color=COLORS["promo"], label="促销")
    ax2.set_xticks(x)
    ax2.set_xticklabels(pivot.index, fontsize=9)
    ax2.yaxis.set_major_formatter(lambda v, _: money(v))
    ax2.legend(frameon=False, fontsize=8)

    risk = category_store.groupby(["category", "store_type"], as_index=False)["low_stock_rate"].mean().nlargest(8, "low_stock_rate")
    ax3 = add_panel(fig, (0.62, 0.22, 0.33, 0.18), "低库存风险排名")
    labels = risk["category"] + "/" + risk["store_type"]
    ax3.barh(labels, risk["low_stock_rate"], color=COLORS["risk"])
    ax3.invert_yaxis()
    ax3.tick_params(axis="y", labelsize=7.5)
    ax3.xaxis.set_major_formatter(lambda v, _: pct(v))
    save(fig, "product_store_diagnosis.png")


def render_business_recommendations(recommendation: pd.DataFrame) -> None:
    fig = dashboard_canvas("经营建议", "把分析结果转成优先投入、观察优化、谨慎投放三类行动。")
    add_filter_strip(fig, ["推荐动作：全部", "品类：全部", "门店类型：全部"])
    action_colors = {"优先投入": COLORS["promo"], "观察优化": COLORS["base"], "谨慎投放": COLORS["risk"]}

    counts = recommendation["recommended_action"].value_counts().reindex(action_colors.keys(), fill_value=0)
    ax = add_panel(fig, (0.035, 0.50, 0.27, 0.30), "建议动作分布")
    ax.bar(counts.index, counts.values, color=[action_colors[key] for key in counts.index])
    ax.set_ylabel("组合数", fontsize=8, color=COLORS["muted"])
    ax.grid(False)

    ax2 = add_panel(fig, (0.34, 0.30, 0.35, 0.50), "优先级矩阵")
    for action, group in recommendation.groupby("recommended_action"):
        ax2.scatter(
            group["revenue"],
            group["low_stock_rate"],
            s=np.clip(group["sales_qty"] / 900, 40, 380),
            color=action_colors.get(action, COLORS["base"]),
            label=action,
            alpha=0.76,
        )
    ax2.xaxis.set_major_formatter(lambda x, _: money(x))
    ax2.yaxis.set_major_formatter(lambda x, _: pct(x))
    ax2.set_xlabel("促销销售额", fontsize=8, color=COLORS["muted"])
    ax2.set_ylabel("低库存率", fontsize=8, color=COLORS["muted"])
    ax2.legend(frameon=False, fontsize=8, loc="upper right")
    add_interaction_note(ax2, "点击气泡 -> 查看建议动作", (0.03, 0.93))

    top = recommendation.sort_values("priority_score", ascending=False).head(7)
    ax3 = fig.add_axes((0.72, 0.30, 0.23, 0.50), facecolor=COLORS["card"])
    ax3.set_xticks([])
    ax3.set_yticks([])
    for spine in ax3.spines.values():
        spine.set_edgecolor(COLORS["border"])
    ax3.text(0.06, 0.93, "Top 经营建议", fontsize=12, fontweight="bold", color=COLORS["title"], transform=ax3.transAxes)
    y = 0.82
    for _, row in top.iterrows():
        color = action_colors.get(row["recommended_action"], COLORS["base"])
        ax3.add_patch(Rectangle((0.06, y - 0.028), 0.018, 0.056, transform=ax3.transAxes, color=color, lw=0))
        ax3.text(0.10, y, f"{row['category']} / {row['store_type']}  {row['recommended_action']}", fontsize=9, color=COLORS["title"], transform=ax3.transAxes)
        ax3.text(0.10, y - 0.045, f"销售额 {money(row['revenue'])} ｜ 低库存率 {pct(row['low_stock_rate'])}", fontsize=8, color=COLORS["muted"], transform=ax3.transAxes)
        y -= 0.115

    note = fig.add_axes((0.035, 0.14, 0.655, 0.10), facecolor=COLORS["card"])
    note.set_xticks([])
    note.set_yticks([])
    for spine in note.spines.values():
        spine.set_edgecolor(COLORS["border"])
    note.text(0.025, 0.56, "面试表达", fontsize=11, fontweight="bold", color=COLORS["title"], transform=note.transAxes)
    note.text(0.16, 0.56, "先讲指标口径，再讲发现，最后落到动作建议。重点突出促销贡献和库存约束的联动判断。", fontsize=9.5, color=COLORS["muted"], transform=note.transAxes)
    save(fig, "business_recommendations.png")


def main() -> None:
    configure_font()
    kpi = pd.read_csv(TABLEAU_DATA_DIR / "kpi_summary.csv").iloc[0]
    monthly = pd.read_csv(TABLEAU_DATA_DIR / "monthly_trend.csv")
    promotion = pd.read_csv(TABLEAU_DATA_DIR / "promotion_effectiveness.csv")
    category_store = pd.read_csv(TABLEAU_DATA_DIR / "category_store_diagnosis.csv")
    recommendation = pd.read_csv(TABLEAU_DATA_DIR / "recommendation_matrix.csv")

    render_business_overview(kpi, monthly)
    render_promotion_effectiveness(promotion)
    render_product_store_diagnosis(category_store)
    render_business_recommendations(recommendation)
    print(f"Rendered dashboard mockups to {SCREENSHOT_DIR}")


if __name__ == "__main__":
    main()
