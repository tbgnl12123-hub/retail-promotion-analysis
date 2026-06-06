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
| `is_promo` | 是否处于促销 |
| `promo_type` | 促销类型 |
| `stock_qty` | 库存数量 |
| `is_low_stock` | 是否低库存，默认口径为 `stock_qty <= 10`，后续可按商品库存分布调整阈值 |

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
