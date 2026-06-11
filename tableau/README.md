# Tableau 交付说明

## 数据连接

推荐优先连接轻量聚合数据：

```text
tableau/data/kpi_summary.csv
tableau/data/monthly_trend.csv
tableau/data/promotion_effectiveness.csv
tableau/data/category_store_diagnosis.csv
tableau/data/recommendation_matrix.csv
```

这些文件适合快速搭建作品集看板，也可以提交到 Git。

如果需要明细钻取，再连接以下 Spark 处理后数据：

```text
data/processed/tableau_ready_sales_csv/part-*.csv
data/processed/tableau_promotion_summary_csv/part-*.csv
```

Spark 导出的 `part-*.csv` 文件名每次可能不同，在 Tableau 中连接每个目录下实际生成的 `part-` 开头 CSV 文件即可。

促销拆分建议优先使用 `is_promo`、`promo_type`、`promo_type_combined`、`promo_bin_1` 与 `promo_discount_2`。其中 `is_promo` 基于促销区间或折扣证据判断，不直接等同于 `promo_type_1` / `promo_type_2` 是否非空。

## 看板页面

1. 经营总览
2. 促销效果
3. 商品与门店诊断
4. 经营建议

最终 Tableau 看板建议具备以下互动能力：

- 顶部筛选器：按月份 / 品类 / 门店类型 / 促销状态 / 推荐动作筛选。
- 点击联动：点击趋势图、热力图、矩阵或气泡后，同页辅助图表跟随过滤。
- Tooltip 解释：展示销售额、销量、低库存率、促销状态，并解释促销判断口径。
- 建议闭环：在“经营建议”页点选组合后，能看到对应 `recommended_action` 和 `priority_score`。

详细搭建步骤见：

```text
tableau/dashboard_build_guide.md
tableau/calculated_fields.md
tableau/style_guide.md
tableau/tableau_public_publish_checklist.md
```

## 交互预览

如果 Tableau Public UI 卡顿，或发布前需要先向面试官展示交互设计，可以打开：

```text
tableau/interactive_preview.html
```

该文件由以下命令生成：

```bash
python src/tableau/render_interactive_preview.py
```

它使用同一组 `tableau/data/*.csv` 聚合数据，包含页面切换、全局筛选器、点击联动和 Tooltip。正式发布 Tableau Public 时，以该预览页作为四页看板的交互参照。

## 截图要求

本项目已提供一组 1366 x 768 的看板预览图，可作为 Tableau 搭建参考，也可先放入作品集文档展示最终效果：

```text
tableau/screenshots/business_overview.png
tableau/screenshots/promotion_effectiveness.png
tableau/screenshots/product_store_diagnosis.png
tableau/screenshots/business_recommendations.png
```

预览图由以下命令生成：

```bash
conda run -n retail-promo python src/tableau/render_dashboard_mockups.py
```

正式完成 Tableau 工作簿后，建议使用同名文件覆盖这些截图，保持 README、作品集文档和 Tableau 看板一致。

## 发布建议

如果使用 Tableau Public，README 中放 Tableau Public 链接。如果只使用本地 Tableau Desktop，README 中放截图和工作簿说明。
