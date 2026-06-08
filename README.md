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

Tableau 看板按 4 个页面规划，截图将在手动导出后保存到 `tableau/screenshots/`。交付说明见 `tableau/README.md`。

计划截图路径：

- 经营总览：`tableau/screenshots/business_overview.png`
- 促销效果：`tableau/screenshots/promotion_effectiveness.png`
- 商品与门店诊断：`tableau/screenshots/product_store_diagnosis.png`
- 经营建议：`tableau/screenshots/business_recommendations.png`

## 核心发现

1. 促销销售占比可以反映业务对促销的依赖程度，需结合品类和门店拆分判断。
2. 不同促销类型在不同商品品类上的效果差异明显，适合优先保留高提升组合。
3. 部分促销场景可能伴随低库存风险，说明促销计划需要和备货策略联动。

## 业务建议

1. 将促销资源优先投向销售提升明显、库存风险可控的品类和门店。
2. 对高促销曝光但销售提升弱的组合减少投放，转向价格、陈列或供给侧优化。
3. 对促销后销量明显回落的商品，复盘是否存在提前透支需求的问题。

## 局限性

本项目中的促销提升指标是代理指标，不代表严格因果推断。若要评估真实促销增量，需要引入实验组 / 对照组设计、倾向得分匹配或更完整的营销活动数据。

## 复现方式

先按 `docs/data_acquisition.md` 下载并解压 Kaggle 数据到 `data/raw/retail_sales_data/`。

```bash
python -m pip install -r requirements.txt
python src/spark/clean_retail_sales.py
python notebooks/promotion_analysis.py
pytest -v
```
