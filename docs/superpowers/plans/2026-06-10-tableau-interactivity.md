# Tableau Interactivity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add clear Tableau interaction guidance and interaction-aware dashboard previews for the retail promotion analysis portfolio project.

**Architecture:** Keep Tableau source data as lightweight CSV exports. Update documentation to describe filters, dashboard actions, and tooltip behavior, then update the Matplotlib preview renderer so screenshots visually communicate interactivity without requiring Tableau automation.

**Tech Stack:** Tableau Public, Python 3.11, pandas, matplotlib, pytest.

---

### Task 1: Document Tableau Interaction Flow

**Files:**
- Modify: `tableau/dashboard_build_guide.md`
- Modify: `tableau/calculated_fields.md`
- Modify: `tableau/README.md`

- [ ] **Step 1: Add interaction section to build guide**

Append a section named `交互搭建步骤` that explains:

- top filters for year/month, category, store type, and promotion status
- Dashboard Filter Actions for same-page linking
- tooltip contents and business interpretation
- per-page action setup for overview, promotion, diagnosis, and recommendations

- [ ] **Step 2: Add tooltip and helper fields**

Update `tableau/calculated_fields.md` with Tableau calculated fields:

```text
促销状态标签
IF [Is Promo] THEN "促销" ELSE "非促销" END

库存风险标签
IF [Low Stock Rate] >= 0.65 THEN "高库存风险"
ELSEIF [Low Stock Rate] >= 0.50 THEN "中库存风险"
ELSE "低库存风险"
END

建议动作排序
CASE [Recommended Action]
WHEN "优先投入" THEN 1
WHEN "观察优化" THEN 2
WHEN "谨慎投放" THEN 3
ELSE 9
END
```

- [ ] **Step 3: Update README expectations**

Clarify that final Tableau delivery should demonstrate:

- filters
- click-to-filter actions
- explanatory tooltips
- recommendation page drill into action labels

### Task 2: Render Interaction-Aware Preview Images

**Files:**
- Modify: `src/tableau/render_dashboard_mockups.py`
- Generate: `tableau/screenshots/business_overview.png`
- Generate: `tableau/screenshots/promotion_effectiveness.png`
- Generate: `tableau/screenshots/product_store_diagnosis.png`
- Generate: `tableau/screenshots/business_recommendations.png`

- [ ] **Step 1: Add reusable filter-strip helper**

Add a helper that draws filter chips at the top of each preview:

```python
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
        x += width + 0.018
```

- [ ] **Step 2: Add reusable interaction-note helper**

Add a helper that draws a compact interaction note inside charts:

```python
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
```

- [ ] **Step 3: Apply helpers to all four pages**

Each page should show a filter strip and at least one interaction note:

- `经营总览`: `点击月份 -> 联动 KPI 与占比`
- `促销效果`: `点击促销类型 / 热力格 -> 联动库存风险`
- `商品与门店诊断`: `点击矩阵格 -> 联动右侧对比`
- `经营建议`: `点击气泡 -> 查看建议动作`

- [ ] **Step 4: Regenerate images**

Run:

```bash
conda run -n retail-promo python src/tableau/render_dashboard_mockups.py
```

Expected: exits with code 0 and writes four 1366 x 768 PNG files.

### Task 3: Verify and Summarize

**Files:**
- Inspect generated screenshots.
- Inspect git diff.

- [ ] **Step 1: Run targeted verification**

Run:

```bash
conda run -n retail-promo python -m py_compile src/tableau/render_dashboard_mockups.py
conda run -n retail-promo pytest tests/test_tableau_exports.py tests/test_data_quality.py -v
git diff --check
```

Expected:

- Python compile exits 0
- pytest reports 7 passed
- git diff check exits 0

- [ ] **Step 2: Report artifact paths**

Final response should include the key screenshot paths and note that Tableau itself is connected to the CSV directory, while the finished interactive behavior is documented for manual Tableau implementation because Tableau UI automation was unreliable.
