# Tableau 四页看板搭建指南

## 数据连接

优先连接 `tableau/data/` 下的轻量聚合 CSV：

```text
tableau/data/kpi_summary.csv
tableau/data/monthly_trend.csv
tableau/data/promotion_effectiveness.csv
tableau/data/category_store_diagnosis.csv
tableau/data/recommendation_matrix.csv
```

这些文件由以下命令生成：

```bash
conda run -n retail-promo python src/tableau/export_tableau_data.py
```

如果想做更自由的明细钻取，再连接：

```text
data/processed/tableau_ready_sales_csv/part-*.csv
```

## 页面 1：经营总览

**目标：** 让面试官在 30 秒内看到项目规模、销售表现、促销占比和库存风险。

**数据源：**

- `kpi_summary.csv`
- `monthly_trend.csv`

**布局：**

1. 顶部 4 个 KPI：
   - 总销售额：`SUM(total_revenue)`
   - 总销量：`SUM(total_sales_qty)`
   - 促销销售额占比：`AVG(promotion_revenue_share)`
   - 低库存率：`AVG(low_stock_rate)`
2. 中部左侧：月度销售额趋势折线图。
   - 列：`month_start`
   - 行：`SUM(revenue)`
   - 颜色：`is_promo`
3. 中部右侧：月度促销销售额占比。
   - 用 `monthly_trend.csv` 做月度促销收入 / 总收入计算，或用堆叠柱展示促销与非促销销售额。
4. 底部：一句业务结论，例如“促销销售额占比约 26.08%，促销贡献显著但仍需结合库存风险判断投放质量”。

**视觉重点：**

- 促销线使用青绿色，非促销线使用蓝灰色。
- 库存风险 KPI 使用橙色小标记。

## 页面 2：促销效果

**目标：** 判断哪些促销类型和品类组合贡献高，哪些只是曝光高但效率一般。

**数据源：**

- `promotion_effectiveness.csv`

**图表：**

1. 促销类型销售额 Top 10 横向条形图。
   - 行：`promo_type`
   - 列：`SUM(revenue)`
   - 筛选：排除 `promo_type = none`，或把 `none` 作为基准单独展示。
2. 品类 x 促销类型热力图。
   - 列：`promo_type`
   - 行：`category`
   - 颜色：`SUM(revenue)`
   - 标签：`SUM(sales_qty)`
3. 低库存率散点图。
   - 列：`SUM(revenue)`
   - 行：`low_stock_rate`
   - 颜色：`category`
   - 大小：`SUM(sales_qty)`

**讲解话术：**

促销类型标签本身不代表促销发生，本项目使用 `promo_bin` 和折扣字段作为促销证据。因此 `none` 代表没有促销证据的销售记录，而不是数据缺失。

## 页面 3：商品与门店诊断

**目标：** 找到高价值商品门店组合，并识别高销售但库存风险偏高的场景。

**数据源：**

- `category_store_diagnosis.csv`

**图表：**

1. 品类 x 门店类型销售矩阵。
   - 行：`category`
   - 列：`store_type`
   - 颜色：`SUM(revenue)`
   - 标签：`low_stock_rate`
2. 促销与非促销对比柱状图。
   - 列：`category`
   - 行：`SUM(revenue)`
   - 颜色：`is_promo`
3. 库存风险排名。
   - 行：`category` + `store_type`
   - 列：`low_stock_rate`
   - 颜色：橙色渐变

**视觉重点：**

将销售额和低库存率分开编码：销售额用蓝/青色，库存风险用橙色。不要让一个颜色同时表达两个含义。

## 页面 4：经营建议

**目标：** 把分析结果转为可执行建议，形成作品集的业务闭环。

**数据源：**

- `recommendation_matrix.csv`

**图表：**

1. 推荐动作分布。
   - 列：`recommended_action`
   - 行：`COUNTD(category + store_type)` 或记录数
   - 颜色：推荐动作颜色
2. 优先级矩阵。
   - 列：`revenue`
   - 行：`low_stock_rate`
   - 颜色：`recommended_action`
   - 大小：`sales_qty`
3. Top 建议表。
   - 字段：`category`、`store_type`、`revenue`、`low_stock_rate`、`priority_score`、`recommended_action`

**页面结论：**

- 优先投入：销售贡献高、低库存风险可控的组合。
- 观察优化：销售贡献较高但库存或效率指标需要继续观察的组合。
- 谨慎投放：低库存风险过高，促销前应先联动备货。

## 截图导出

完成后导出 PNG 到：

```text
tableau/screenshots/business_overview.png
tableau/screenshots/promotion_effectiveness.png
tableau/screenshots/product_store_diagnosis.png
tableau/screenshots/business_recommendations.png
```

截图建议使用统一尺寸，页面标题放左上角，右上角保留数据口径小注释。
