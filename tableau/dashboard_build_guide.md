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

**交互设置：**

- 在仪表板顶部展示筛选器：`month_start`、`is_promo`。如果连接全量明细数据，也可以追加 `category`、`store_type`。
- 对月度销售额趋势图设置 Dashboard Action：
  - 菜单路径：`仪表板` -> `操作` -> `添加操作` -> `筛选器`。
  - 源工作表：月度销售额趋势图。
  - 目标工作表：月度促销收入占比、KPI 相关工作表。
  - 运行操作：选择。
  - 清除选择时：显示所有值。
- Tooltip 建议展示：月份、促销状态、销售额、销量、低库存率、平均成交价。
- 面试演示方式：点击某个月份，说明 KPI 与促销占比会跟随变化，用来判断促销峰值是否伴随库存风险。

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

**交互设置：**

- 顶部展示筛选器：`category`、`promo_type`。
- 对“促销类型销售额 Top 10”设置 Dashboard Filter Action：
  - 源工作表：促销类型 Top 10。
  - 目标工作表：品类 x 促销类型热力图、低库存率散点图。
  - 清除选择时：显示所有值。
- 对热力图设置第二个 Filter Action：
  - 源工作表：品类 x 促销类型热力图。
  - 目标工作表：低库存率散点图。
  - 目标筛选字段：`category` 和 `promo_type`。
- Tooltip 建议展示：品类、促销类型、销售额、销量、低库存率、平均成交价，并加入一句“促销判断来自 promo_bin / discount 证据”。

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

**交互设置：**

- 顶部展示筛选器：`category`、`store_type`、`is_promo`。
- 对品类 x 门店类型销售矩阵设置 Dashboard Filter Action：
  - 源工作表：品类 x 门店类型销售矩阵。
  - 目标工作表：促销与非促销对比柱状图、库存风险排名。
  - 目标筛选字段：`category` 和 `store_type`。
- Tooltip 建议展示：品类、门店类型、促销状态、销售额、销量、低库存率。
- 面试演示方式：点击 H00 / ST04 这类高贡献格子，说明右侧图表如何同步定位高价值组合和库存风险。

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

**交互设置：**

- 顶部展示筛选器：`recommended_action`，默认显示全部。
- 对优先级矩阵设置 Dashboard Filter Action：
  - 源工作表：优先级矩阵。
  - 目标工作表：Top 建议表或右侧建议卡片。
  - 目标筛选字段：`category` 和 `store_type`。
- 推荐动作颜色保持固定：
  - 优先投入：青绿色。
  - 观察优化：蓝灰色。
  - 谨慎投放：橙色。
- 面试演示方式：先筛选“优先投入”，再点击某个气泡，右侧表格展示对应品类、门店类型、低库存率、优先级评分和建议动作。

## 交互搭建步骤

### 1. 放置顶部筛选器

每页只放对业务解释有帮助的筛选器，不要堆满字段。推荐：

| 页面 | 筛选器 |
| --- | --- |
| 经营总览 | `month_start`、`is_promo` |
| 促销效果 | `category`、`promo_type` |
| 商品与门店诊断 | `category`、`store_type`、`is_promo` |
| 经营建议 | `recommended_action` |

如果连接全量明细数据，`category` 和 `store_type` 可以作为跨页统一筛选器；如果只连接聚合 CSV，则每页筛选器按各自数据源设置即可。

### 2. 设置 Dashboard Filter Action

在每个仪表板中：

1. 点击顶部菜单 `仪表板`。
2. 选择 `操作`。
3. 点击 `添加操作` -> `筛选器`。
4. 将“运行操作”设为 `选择`。
5. 将“清除选择时”设为 `显示所有值`。
6. 源工作表选择用户会点击的主图，目标工作表选择需要联动变化的辅助图。

推荐动作关系：

| 页面 | 源图表 | 目标图表 |
| --- | --- | --- |
| 经营总览 | 月度销售额趋势 | KPI、月度促销收入占比 |
| 促销效果 | 促销类型 Top 10、热力图 | 低库存率散点图 |
| 商品与门店诊断 | 品类 x 门店类型矩阵 | 促销对比、库存风险排名 |
| 经营建议 | 优先级矩阵 | Top 建议表 / 建议卡片 |

### 3. 优化 Tooltip

Tooltip 不写长段说明，保留 4-6 个关键字段和一句业务解释即可：

```text
销售额：<SUM(revenue)>
销量：<SUM(sales_qty)>
低库存率：<Low Stock Rate>
促销状态：<Promotion Status Label>
说明：促销判断来自 promo_bin / discount 证据。
```

### 4. 面试演示顺序

1. 在“经营总览”筛选促销状态，展示促销贡献和低库存风险。
2. 在“促销效果”点击 H01-PR05 或 H00-PR03，说明高贡献促销组合。
3. 在“商品与门店诊断”点击高销售矩阵格，定位品类和门店类型。
4. 在“经营建议”点击优先级矩阵，将发现落到“优先投入 / 观察优化 / 谨慎投放”。

## 截图导出

完成后导出 PNG 到：

```text
tableau/screenshots/business_overview.png
tableau/screenshots/promotion_effectiveness.png
tableau/screenshots/product_store_diagnosis.png
tableau/screenshots/business_recommendations.png
```

截图建议使用统一尺寸，页面标题放左上角，右上角保留数据口径小注释。
