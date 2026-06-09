# 新零售促销有效性与经营优化分析

## 项目背景

本项目模拟新零售企业促销运营分析场景。企业开展多种促销活动后，需要判断促销是否真正提升销售表现，并识别值得继续投入的商品、门店和促销类型。

## 业务问题

1. 促销相比非促销期间，是否真的提升了销售表现？
2. 哪些促销类型、商品品类、门店和时间段表现最好？
3. 促销是否带来了库存压力、低库存风险或促销后销量回落？
4. 下一轮促销资源应该优先投向哪里？

## 数据来源

- Kaggle Retail Sales Data by Berkay Alan
- 数据地址：https://www.kaggle.com/datasets/berkayalan/retail-sales-data
- 时间范围：2017 年至 2019 年

## 技术栈

- PySpark：数据清洗、表关联、指标加工
- Python / pandas：探索性分析与指标验证
- Tableau：经营看板与可视化呈现
- pytest：数据质量函数和清洗逻辑测试

## 项目流程

```text
Kaggle CSV -> PySpark 清洗与指标加工 -> Python EDA -> Tableau 看板 -> 业务建议
```

## Tableau 看板

Tableau 看板按 4 个页面规划：经营总览、促销效果、商品与门店诊断、经营建议。交付说明见 `tableau/README.md`。

已生成 Tableau 轻量聚合数据源：

- KPI 汇总：`tableau/data/kpi_summary.csv`
- 月度趋势：`tableau/data/monthly_trend.csv`
- 促销效果：`tableau/data/promotion_effectiveness.csv`
- 商品与门店诊断：`tableau/data/category_store_diagnosis.csv`
- 经营建议：`tableau/data/recommendation_matrix.csv`

搭建指南：

- 四页看板搭建：`tableau/dashboard_build_guide.md`
- 计算字段：`tableau/calculated_fields.md`
- 视觉规范：`tableau/style_guide.md`

已生成 EDA 辅助图：

- 月度促销趋势：`tableau/screenshots/monthly_promotion_trend.png`

计划截图路径：

- 经营总览：`tableau/screenshots/business_overview.png`
- 促销效果：`tableau/screenshots/promotion_effectiveness.png`
- 商品与门店诊断：`tableau/screenshots/product_store_diagnosis.png`
- 经营建议：`tableau/screenshots/business_recommendations.png`

## 关键结果

1. 全量清洗后得到 19,454,838 条 `date x store_id x product_id` 粒度销售记录，总销售额约 37,700,236.56。
2. 基于促销区间和折扣证据识别促销记录，促销销售额占比约 26.08%，避免把仅有促销类型标签的记录误判为促销。
3. `H01 - PR05`、`H00 - PR03`、`H00 - PR10` 等组合进入促销销售额排名前列，可作为 Tableau 促销效果页面的重点分析对象。
4. 低库存天数在高销售品类中较集中，促销效果分析需要同步观察库存风险，避免把缺货造成的销售损失误判为促销无效。

## 业务建议

1. 将促销资源优先投向销售提升明显、库存风险可控的品类和门店。
2. 对高促销曝光但销售提升弱的组合减少投放，转向价格、陈列或供给侧优化。
3. 对促销后销量明显回落的商品，复盘是否存在提前透支需求的问题。

## 局限性

本项目中的促销提升指标是代理指标，不代表严格因果推断。若要评估真实促销增量，需要引入实验组 / 对照组设计、倾向得分匹配或更完整的营销活动数据。

## 复现方式

先按 `docs/data_acquisition.md` 下载并解压 Kaggle 数据到 `data/raw/retail_sales_data/`。
如果下载后出现 `archive-3/sales.csv/sales.csv` 这类嵌套路径，请把内部 `sales.csv` 复制到 `data/raw/retail_sales_data/sales.csv`。

```bash
python -m pip install -r requirements.txt
python src/spark/clean_retail_sales.py
python notebooks/promotion_analysis.py
pytest -v
```
