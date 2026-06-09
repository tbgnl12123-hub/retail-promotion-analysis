# 指标口径说明

## 分析粒度

主分析宽表粒度：

```text
date x store_id x product_id
```

## 核心字段

| 字段 | 含义 |
| --- | --- |
| `date` | 销售日期 |
| `store_id` | 门店 ID |
| `product_id` | 商品 ID |
| `sales_qty` | 销量 |
| `revenue` | 销售额 |
| `avg_selling_price` | 平均售价 |
| `is_promo` | 是否处于促销，基于促销区间或折扣证据判断 |
| `promo_type` | 主促销类型，用于基础促销/非促销分析，仅在有促销证据时取值 |
| `promo_type_combined` | 促销组合，用于观察同时存在多种促销类型的场景 |
| `promo_bin_1` | 第一类促销区间 |
| `promo_bin_2` | 第二类促销区间 |
| `promo_discount_2` | 第二类促销折扣 |
| `promo_discount_type_2` | 第二类促销折扣类型 |
| `stock_qty` | 库存数量 |
| `is_low_stock` | 是否低库存，默认口径为 `stock_qty <= 10`，后续可按商品库存分布调整阈值 |

## 原始字段映射

真实 Kaggle 数据与项目分析宽表的字段名不完全一致。PySpark 清洗脚本会做以下标准化：

| 原始文件 | 原始字段 | 清洗后字段 | 说明 |
| --- | --- | --- | --- |
| `sales.csv` | `sales` | `sales_qty` | 销量，并显式转为 double |
| `sales.csv` | `stock` | `stock_qty` | 库存，并显式转为 double |
| `sales.csv` | `revenue` | `revenue` | 销售额，并显式转为 double |
| `sales.csv` | `price` | `price` | 标价，并显式转为 double |
| `sales.csv` | `promo_type_1` / `promo_type_2` | `promo_type` | 有促销证据时取第一个有效促销类型 |
| `sales.csv` | `promo_type_1` / `promo_type_2` | `promo_type_combined` | 拼接有促销证据的促销类型，例如 `PR14+PR03` |
| `sales.csv` | `promo_bin_1` / `promo_bin_2` | `promo_bin_1` / `promo_bin_2` | 促销区间字段，用于判断促销发生和 Tableau 拆分 |
| `sales.csv` | `promo_discount_2` / `promo_discount_type_2` | 原字段保留 | 第二类促销折扣信息 |
| `product_hierarchy.csv` | `hierarchy1_id` | `category` | 一级商品层级，作为品类代理字段 |
| `product_hierarchy.csv` | `hierarchy2_id` | `subcategory` | 二级商品层级，作为子品类代理字段 |
| `store_cities.csv` | `city_id` | `city` | 城市 ID |
| `store_cities.csv` | `storetype_id` | `store_type` | 门店类型 |
| `store_cities.csv` | `store_size` | `store_size` | 门店规模，并显式转为 int |

## 指标定义

| 指标 | 公式 | 用途 |
| --- | --- | --- |
| 销售额 | `sum(revenue)` | 衡量整体销售表现 |
| 销量 | `sum(sales_qty)` | 衡量商品动销规模 |
| 平均售价 | `sum(revenue) / sum(sales_qty)` | 观察价格变化 |
| 促销销售占比 | `sum(if is_promo then revenue else 0) / sum(revenue)` | 衡量销售对促销的依赖 |
| 促销销量提升率 | `(promo_avg_sales_qty - non_promo_avg_sales_qty) / non_promo_avg_sales_qty` | 近似衡量促销有效性 |
| 促销销售额提升率 | `(promo_avg_revenue - non_promo_avg_revenue) / non_promo_avg_revenue` | 近似衡量促销带来的销售额变化 |
| 低库存率 | `low_stock_days / total_days` | 衡量库存风险 |
| 促销后销量回落率 | `(promo_avg_sales_qty - post_promo_avg_sales_qty) / promo_avg_sales_qty` | 观察促销结束后的需求回落 |

## 口径说明

真实 Kaggle 数据中，`promo_type_1` 与 `promo_type_2` 在大量记录中非空，更像促销类型标签，不适合单独作为“是否促销”的判断依据。因此本项目用 `promo_bin_1`、`promo_bin_2`、`promo_discount_2`、`promo_discount_type_2` 是否有值作为促销发生证据。

`promo_type` 是为了基础分析构造的主促销类型代理字段。当多类促销证据同时存在时，`promo_type` 取第一个有效促销类型，`promo_type_combined` 保留组合口径用于 Tableau 深挖。

促销提升指标是代理指标，不代表严格因果推断。项目会在 README 中说明限制：真实因果分析需要更严格的实验设计或对照组匹配。

## 计算口径

- 所有基础指标先在 `date x store_id x product_id` 粒度上计算，再按 Tableau 或 Notebook 中选择的维度汇总。
- `promo_avg_sales_qty` 表示同一 `store_id x product_id` 在促销日的日均销量。
- `non_promo_avg_sales_qty` 表示同一 `store_id x product_id` 在非促销日的日均销量。
- `promo_avg_revenue` 表示同一 `store_id x product_id` 在促销日的日均销售额。
- `non_promo_avg_revenue` 表示同一 `store_id x product_id` 在非促销日的日均销售额。
- `post_promo_avg_sales_qty` 表示促销结束后 7 天内，同一 `store_id x product_id` 的日均销量。
- 如果提升率分母为 0 或为空，结果记为空值，不强行填充为 0。
- `low_stock_days` 是 `is_low_stock = true` 的明细天数。
- `total_days` 是当前分析维度下的明细天数，基础粒度仍为 `date x store_id x product_id`。
