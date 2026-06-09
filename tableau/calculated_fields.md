# Tableau 计算字段清单

本文档用于在 Tableau 中复现本项目看板。建议优先连接 `tableau/data/*.csv` 聚合数据源；如果连接全量 `data/processed/tableau_ready_sales_csv/part-*.csv`，也可以使用同名字段创建计算字段。

## 通用格式字段

### 销售额（万元）

```text
SUM([revenue]) / 10000
```

格式设置为数字，保留 1 位小数，后缀写在标题中。

### 销量（万件）

```text
SUM([sales_qty]) / 10000
```

格式设置为数字，保留 1 位小数。

### 低库存率

```text
SUM([low_stock_days]) / SUM([rows])
```

格式设置为百分比，保留 1 位小数。

## 经营总览页

### 促销销售额占比

如果使用 `kpi_summary.csv`：

```text
AVG([promotion_revenue_share])
```

如果使用全量明细：

```text
SUM(IF [is_promo] THEN [revenue] ELSE 0 END) / SUM([revenue])
```

格式设置为百分比，保留 1 位小数。

### 平均成交价

```text
SUM([revenue]) / SUM([sales_qty])
```

格式设置为货币或数字，保留 2 位小数。

## 促销效果页

### 促销状态标签

```text
IF [is_promo] THEN "促销" ELSE "非促销" END
```

用于颜色、筛选器和趋势线拆分。

### 促销类型展示

```text
IF [promo_type] = "none" THEN "非促销" ELSE [promo_type] END
```

用于避免图例中出现英文 `none`。

### 单记录平均销售额

```text
SUM([revenue]) / SUM([rows])
```

用于 `promotion_effectiveness.csv` 和 `category_store_diagnosis.csv`。

## 经营建议页

### 推荐动作颜色

```text
CASE [recommended_action]
WHEN "优先投入" THEN "优先投入"
WHEN "谨慎投放" THEN "谨慎投放"
ELSE "观察优化"
END
```

颜色建议：

- 优先投入：青绿色
- 观察优化：蓝灰色
- 谨慎投放：橙色

### 优先级说明

```text
"评分 " + STR(ROUND([priority_score], 2))
```

用于 tooltip，让面试官理解排序依据。
