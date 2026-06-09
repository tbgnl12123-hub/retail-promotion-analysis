# Tableau 交付说明

## 数据连接

Tableau 连接以下处理后数据：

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

## 截图要求

完成 Tableau 工作簿后，将核心页面截图保存到：

```text
tableau/screenshots/business_overview.png
tableau/screenshots/promotion_effectiveness.png
tableau/screenshots/product_store_diagnosis.png
tableau/screenshots/business_recommendations.png
```

## 发布建议

如果使用 Tableau Public，README 中放 Tableau Public 链接。如果只使用本地 Tableau Desktop，README 中放截图和工作簿说明。
