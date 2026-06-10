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

如果 Tableau 将字段识别为字符串，使用：

```text
IF LOWER(STR([is_promo])) = "true" THEN "促销" ELSE "非促销" END
```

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

### 库存风险标签

```text
IF [Low Stock Rate] >= 0.65 THEN "高库存风险"
ELSEIF [Low Stock Rate] >= 0.50 THEN "中库存风险"
ELSE "低库存风险"
END
```

用于 tooltip 和库存风险排名，帮助面试官快速理解橙色风险信号。

如果没有单独创建 `[Low Stock Rate]` 字段，可以将公式写成：

```text
IF SUM([low_stock_days]) / SUM([rows]) >= 0.65 THEN "高库存风险"
ELSEIF SUM([low_stock_days]) / SUM([rows]) >= 0.50 THEN "中库存风险"
ELSE "低库存风险"
END
```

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

### 推荐动作排序

```text
CASE [recommended_action]
WHEN "优先投入" THEN 1
WHEN "观察优化" THEN 2
WHEN "谨慎投放" THEN 3
ELSE 9
END
```

用于让“优先投入 / 观察优化 / 谨慎投放”按业务优先级排序，而不是按中文拼音或 Tableau 默认顺序。

### 优先级说明

```text
"评分 " + STR(ROUND([priority_score], 2))
```

用于 tooltip，让面试官理解排序依据。

## Tooltip 模板

### 经营总览 / 促销效果

```text
月份 / 组合：<维度字段>
销售额：<SUM(revenue)>
销量：<SUM(sales_qty)>
促销状态：<促销状态标签>
低库存率：<低库存率>
说明：促销判断来自 promo_bin / discount 证据。
```

### 商品与门店诊断

```text
品类：<category>
门店类型：<store_type>
销售额：<SUM(revenue)>
促销状态：<促销状态标签>
库存风险：<库存风险标签>
```

### 经营建议

```text
品类：<category>
门店类型：<store_type>
推荐动作：<recommended_action>
优先级：<优先级说明>
低库存率：<low_stock_rate>
```
