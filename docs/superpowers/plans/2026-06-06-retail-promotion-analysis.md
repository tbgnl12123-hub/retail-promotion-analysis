# 新零售促销有效性与经营优化分析 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 从零完成一个面向应届数据分析岗位的“新零售促销有效性与经营优化分析”作品集项目。

**Architecture:** 当前仓库根目录就是项目根目录。项目采用 `Kaggle CSV -> PySpark 清洗与指标加工 -> Python EDA -> Tableau 看板 -> README/简历表达` 的链路，代码、文档、测试和 Tableau 交付物分别放在独立目录中。大体量数据文件不进入 Git，仓库只保留代码、样例数据、文档、截图和可复现说明。

**Tech Stack:** Python 3.11+, PySpark, pandas, pytest, matplotlib, seaborn, Jupyter, Tableau Public/Desktop, Kaggle Retail Sales Data.

---

## File Structure

计划创建和维护这些文件：

- Create: `requirements.txt` - Python 依赖清单
- Create: `README.md` - 项目首页，最终展示业务问题、方法、看板截图、发现和建议
- Create: `docs/data_acquisition.md` - Kaggle 数据下载与本地放置说明
- Create: `docs/metrics_definition.md` - 指标口径与字段说明
- Create: `docs/tableau_design_guide.md` - Tableau 看板布局、美化规范和交互要求
- Create: `docs/resume_project_description.md` - 中文简历项目描述与面试讲法
- Create: `src/utils/data_quality.py` - 可复用数据质量检查函数
- Create: `tests/test_data_quality.py` - 数据质量函数单元测试
- Create: `tests/conftest.py` - pytest 与 Spark 测试夹具
- Create: `tests/fixtures/raw/sales_sample.csv` - 小样本销售数据
- Create: `tests/fixtures/raw/product_hierarchy_sample.csv` - 小样本商品层级数据
- Create: `tests/fixtures/raw/store_cities_sample.csv` - 小样本门店城市数据
- Create: `src/spark/clean_retail_sales.py` - PySpark 清洗、关联、指标加工和导出脚本
- Create: `tests/test_clean_retail_sales.py` - PySpark 清洗逻辑测试
- Create: `notebooks/promotion_analysis.ipynb` - EDA 与业务洞察 Notebook
- Create: `notebooks/promotion_analysis.py` - Notebook 对应的可审阅 Python 脚本版本
- Create: `tableau/README.md` - Tableau 工作簿、数据连接和截图说明
- Create: `tableau/screenshots/.gitkeep` - 看板截图目录占位文件
- Create: `data/raw/.gitkeep` - 原始数据目录占位文件
- Create: `data/processed/.gitkeep` - 处理后数据目录占位文件
- Modify: `.gitignore` - 保持大文件、临时文件和 Tableau 本地导出不进入 Git

## Task 1: Project Skeleton And Environment

**Files:**
- Create: `requirements.txt`
- Create: `README.md`
- Create: `data/raw/.gitkeep`
- Create: `data/processed/.gitkeep`
- Create: `src/spark/.gitkeep`
- Create: `src/utils/.gitkeep`
- Create: `notebooks/.gitkeep`
- Create: `tableau/screenshots/.gitkeep`
- Create: `tests/fixtures/raw/.gitkeep`

- [ ] **Step 1: Create directories**

Run:

```bash
mkdir -p data/raw data/processed src/spark src/utils notebooks tableau/screenshots tests/fixtures/raw docs
touch data/raw/.gitkeep data/processed/.gitkeep src/spark/.gitkeep src/utils/.gitkeep notebooks/.gitkeep tableau/screenshots/.gitkeep tests/fixtures/raw/.gitkeep
```

Expected: command exits with code 0.

- [ ] **Step 2: Create `requirements.txt`**

Write:

```text
pyspark==3.5.1
pandas==2.2.2
numpy==1.26.4
matplotlib==3.8.4
seaborn==0.13.2
jupyter==1.0.0
pytest==8.2.2
pyarrow==16.1.0
kaggle==1.6.14
```

- [ ] **Step 3: Create initial `README.md`**

Write:

```markdown
# 新零售促销有效性与经营优化分析

本项目是面向数据分析岗位的作品集项目，围绕 Kaggle 零售销售数据，分析促销活动是否真正提升销售表现，并识别高效促销组合、低效投放场景和潜在库存风险。

## 业务问题

1. 促销相比非促销期间，是否提升了销售表现？
2. 哪些促销类型、商品品类、门店和时间段表现最好？
3. 促销是否带来库存压力、低库存风险或促销后销量回落？
4. 下一轮促销资源应该优先投向哪里？

## 技术路线

```text
Kaggle CSV -> PySpark 清洗与指标加工 -> Python EDA -> Tableau 看板 -> 业务建议
```

## 项目结构

```text
data/raw/          原始数据，本目录不提交大文件
data/processed/    处理后数据，本目录不提交大文件
src/spark/         PySpark 清洗与指标加工脚本
src/utils/         数据质量检查工具
notebooks/         EDA 与洞察分析
tableau/           Tableau 工作簿说明与看板截图
docs/              数据、指标、看板和简历文档
tests/             单元测试和小样本数据
```

## 当前状态

项目处于实施阶段。数据源、指标口径、清洗脚本、EDA 和 Tableau 看板将按计划逐步完成。
```

- [ ] **Step 4: Verify skeleton**

Run:

```bash
find . -maxdepth 3 -type d | sort
test -f requirements.txt
test -f README.md
```

Expected: directory list includes `data/raw`, `data/processed`, `src/spark`, `src/utils`, `notebooks`, `tableau/screenshots`, `tests/fixtures/raw`, and both `test` commands exit with code 0.

- [ ] **Step 5: Commit**

Run:

```bash
git add requirements.txt README.md data/raw/.gitkeep data/processed/.gitkeep src/spark/.gitkeep src/utils/.gitkeep notebooks/.gitkeep tableau/screenshots/.gitkeep tests/fixtures/raw/.gitkeep
git commit -m "chore: scaffold retail promotion analysis project"
```

Expected: commit succeeds.

## Task 2: Data Acquisition And Metric Documentation

**Files:**
- Create: `docs/data_acquisition.md`
- Create: `docs/metrics_definition.md`

- [ ] **Step 1: Create `docs/data_acquisition.md`**

Write:

```markdown
# 数据获取说明

## 主数据集

本项目使用 Kaggle 数据集 `Retail Sales Data`：

- 地址：https://www.kaggle.com/datasets/berkayalan/retail-sales-data
- 作者：Berkay Alan
- 许可证：CC0 Public Domain
- 场景：土耳其零售公司销售数据
- 时间范围：2017 年至 2019 年

## 下载方式

优先使用 Kaggle CLI：

```bash
kaggle datasets download -d berkayalan/retail-sales-data -p data/raw
unzip data/raw/retail-sales-data.zip -d data/raw/retail_sales_data
```

如果 Kaggle CLI 未配置，可在浏览器打开数据集页面手动下载压缩包，并解压到：

```text
data/raw/retail_sales_data/
```

## 期望文件

解压后至少应包含：

```text
data/raw/retail_sales_data/sales.csv
data/raw/retail_sales_data/product_hierarchy.csv
data/raw/retail_sales_data/store_cities.csv
```

## 数据提交规则

`data/raw/` 与 `data/processed/` 中的大文件不提交到 Git。仓库通过脚本、文档和样例数据保证项目可复现。
```

- [ ] **Step 2: Create `docs/metrics_definition.md`**

Write:

```markdown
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
| `is_low_stock` | 是否低库存 |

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
```

- [ ] **Step 3: Verify docs render as Markdown**

Run:

```bash
python -m pip install -r requirements.txt
python - <<'PY'
from pathlib import Path
for path in ["docs/data_acquisition.md", "docs/metrics_definition.md"]:
    text = Path(path).read_text(encoding="utf-8")
    assert "# " in text
print("docs ok")
PY
```

Expected: output includes `docs ok`.

- [ ] **Step 4: Commit**

Run:

```bash
git add docs/data_acquisition.md docs/metrics_definition.md
git commit -m "docs: add data acquisition and metric definitions"
```

Expected: commit succeeds.

## Task 3: Data Quality Utility With Unit Tests

**Files:**
- Create: `src/utils/data_quality.py`
- Create: `tests/test_data_quality.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_data_quality.py`:

```python
import pandas as pd

from src.utils.data_quality import (
    check_required_columns,
    duplicate_key_count,
    null_report,
    require_non_negative,
)


def test_check_required_columns_returns_missing_columns():
    df = pd.DataFrame({"date": ["2019-01-01"], "store_id": [1]})

    missing = check_required_columns(df, ["date", "store_id", "product_id"])

    assert missing == ["product_id"]


def test_duplicate_key_count_counts_duplicate_grain_rows():
    df = pd.DataFrame(
        {
            "date": ["2019-01-01", "2019-01-01", "2019-01-02"],
            "store_id": [1, 1, 1],
            "product_id": [10, 10, 10],
        }
    )

    count = duplicate_key_count(df, ["date", "store_id", "product_id"])

    assert count == 1


def test_null_report_returns_null_counts_and_rates():
    df = pd.DataFrame({"a": [1, None, 3], "b": [None, None, 9]})

    report = null_report(df)

    assert report.loc["a", "null_count"] == 1
    assert report.loc["b", "null_count"] == 2
    assert round(report.loc["b", "null_rate"], 2) == 0.67


def test_require_non_negative_raises_for_negative_values():
    df = pd.DataFrame({"revenue": [10.0, -1.0]})

    try:
        require_non_negative(df, ["revenue"])
    except ValueError as exc:
        assert "revenue" in str(exc)
    else:
        raise AssertionError("Expected ValueError for negative revenue")
```

- [ ] **Step 2: Run tests and verify they fail**

Run:

```bash
pytest tests/test_data_quality.py -v
```

Expected: FAIL with `ModuleNotFoundError` or import errors because `src/utils/data_quality.py` does not exist yet.

- [ ] **Step 3: Implement `src/utils/data_quality.py`**

Write:

```python
from __future__ import annotations

from collections.abc import Sequence

import pandas as pd


def check_required_columns(df: pd.DataFrame, required_columns: Sequence[str]) -> list[str]:
    """Return required columns that are missing from a DataFrame."""
    columns = set(df.columns)
    return [column for column in required_columns if column not in columns]


def duplicate_key_count(df: pd.DataFrame, key_columns: Sequence[str]) -> int:
    """Count duplicate rows for a declared table grain."""
    missing = check_required_columns(df, key_columns)
    if missing:
        raise ValueError(f"Missing key columns: {missing}")
    return int(df.duplicated(subset=list(key_columns), keep="first").sum())


def null_report(df: pd.DataFrame) -> pd.DataFrame:
    """Return null counts and null rates by column."""
    row_count = len(df)
    null_counts = df.isna().sum()
    if row_count == 0:
        null_rates = null_counts.astype(float)
    else:
        null_rates = null_counts / row_count
    return pd.DataFrame({"null_count": null_counts, "null_rate": null_rates})


def require_non_negative(df: pd.DataFrame, columns: Sequence[str]) -> None:
    """Raise ValueError when numeric columns contain negative values."""
    missing = check_required_columns(df, columns)
    if missing:
        raise ValueError(f"Missing numeric columns: {missing}")

    failing_columns = []
    for column in columns:
        if (df[column].dropna() < 0).any():
            failing_columns.append(column)

    if failing_columns:
        raise ValueError(f"Columns contain negative values: {failing_columns}")
```

- [ ] **Step 4: Run tests and verify they pass**

Run:

```bash
pytest tests/test_data_quality.py -v
```

Expected: all 4 tests PASS.

- [ ] **Step 5: Commit**

Run:

```bash
git add src/utils/data_quality.py tests/test_data_quality.py
git commit -m "test: add data quality utilities"
```

Expected: commit succeeds.

## Task 4: PySpark Cleaning Pipeline With Sample Tests

**Files:**
- Create: `tests/conftest.py`
- Create: `tests/fixtures/raw/sales_sample.csv`
- Create: `tests/fixtures/raw/product_hierarchy_sample.csv`
- Create: `tests/fixtures/raw/store_cities_sample.csv`
- Create: `tests/test_clean_retail_sales.py`
- Create: `src/spark/clean_retail_sales.py`

- [ ] **Step 1: Create sample raw CSV files**

Create `tests/fixtures/raw/sales_sample.csv`:

```csv
date,store_id,product_id,sales_qty,revenue,stock_qty,price,promo_type
2019-01-01,1,100,10,100.0,30,10.0,discount
2019-01-02,1,100,6,66.0,18,11.0,
2019-01-03,1,100,14,126.0,8,9.0,bundle
2019-01-01,2,200,5,75.0,40,15.0,
```

Create `tests/fixtures/raw/product_hierarchy_sample.csv`:

```csv
product_id,category,subcategory
100,beverage,tea
200,food,snack
```

Create `tests/fixtures/raw/store_cities_sample.csv`:

```csv
store_id,city,store_type,store_size
1,Istanbul,urban,large
2,Ankara,suburban,medium
```

- [ ] **Step 2: Create Spark pytest fixture**

Create `tests/conftest.py`:

```python
import pytest
from pyspark.sql import SparkSession


@pytest.fixture(scope="session")
def spark():
    session = (
        SparkSession.builder.master("local[2]")
        .appName("retail-promotion-analysis-tests")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    yield session
    session.stop()
```

- [ ] **Step 3: Write failing PySpark tests**

Create `tests/test_clean_retail_sales.py`:

```python
from pathlib import Path

from src.spark.clean_retail_sales import build_curated_sales


def test_build_curated_sales_creates_expected_fields(spark):
    fixture_dir = Path("tests/fixtures/raw")

    df = build_curated_sales(
        spark=spark,
        sales_path=str(fixture_dir / "sales_sample.csv"),
        product_path=str(fixture_dir / "product_hierarchy_sample.csv"),
        store_path=str(fixture_dir / "store_cities_sample.csv"),
    )

    expected_columns = {
        "date",
        "year",
        "month",
        "weekofyear",
        "weekday",
        "store_id",
        "product_id",
        "sales_qty",
        "revenue",
        "stock_qty",
        "avg_selling_price",
        "promo_type",
        "is_promo",
        "is_low_stock",
        "category",
        "subcategory",
        "city",
        "store_type",
        "store_size",
    }

    assert expected_columns.issubset(set(df.columns))
    assert df.count() == 4


def test_build_curated_sales_flags_promo_and_low_stock(spark):
    fixture_dir = Path("tests/fixtures/raw")

    rows = (
        build_curated_sales(
            spark=spark,
            sales_path=str(fixture_dir / "sales_sample.csv"),
            product_path=str(fixture_dir / "product_hierarchy_sample.csv"),
            store_path=str(fixture_dir / "store_cities_sample.csv"),
        )
        .select("date", "product_id", "is_promo", "is_low_stock")
        .orderBy("date", "product_id")
        .collect()
    )

    promo_flags = {(row["date"].isoformat(), row["product_id"]): row["is_promo"] for row in rows}
    low_stock_flags = {(row["date"].isoformat(), row["product_id"]): row["is_low_stock"] for row in rows}

    assert promo_flags[("2019-01-01", 100)] is True
    assert promo_flags[("2019-01-02", 100)] is False
    assert low_stock_flags[("2019-01-03", 100)] is True
```

- [ ] **Step 4: Run tests and verify they fail**

Run:

```bash
pytest tests/test_clean_retail_sales.py -v
```

Expected: FAIL with import error because `src/spark/clean_retail_sales.py` does not exist.

- [ ] **Step 5: Implement `src/spark/clean_retail_sales.py`**

Write:

```python
from __future__ import annotations

import argparse
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql import types as T


SALES_SCHEMA = T.StructType(
    [
        T.StructField("date", T.StringType(), True),
        T.StructField("store_id", T.IntegerType(), True),
        T.StructField("product_id", T.IntegerType(), True),
        T.StructField("sales_qty", T.DoubleType(), True),
        T.StructField("revenue", T.DoubleType(), True),
        T.StructField("stock_qty", T.DoubleType(), True),
        T.StructField("price", T.DoubleType(), True),
        T.StructField("promo_type", T.StringType(), True),
    ]
)


def read_csv(spark: SparkSession, path: str, schema: T.StructType | None = None) -> DataFrame:
    reader = spark.read.option("header", True)
    if schema is not None:
        reader = reader.schema(schema)
    else:
        reader = reader.option("inferSchema", True)
    return reader.csv(path)


def standardize_sales(sales_df: DataFrame) -> DataFrame:
    return (
        sales_df.withColumn("date", F.to_date("date"))
        .withColumn("promo_type", F.trim(F.col("promo_type")))
        .withColumn(
            "promo_type",
            F.when(F.col("promo_type").isNull() | (F.col("promo_type") == ""), F.lit("none")).otherwise(F.col("promo_type")),
        )
        .withColumn("is_promo", F.col("promo_type") != F.lit("none"))
        .withColumn(
            "avg_selling_price",
            F.when(F.col("sales_qty") > 0, F.col("revenue") / F.col("sales_qty")).otherwise(F.lit(None).cast("double")),
        )
        .withColumn("is_low_stock", F.col("stock_qty") <= F.lit(10))
        .withColumn("year", F.year("date"))
        .withColumn("month", F.month("date"))
        .withColumn("weekofyear", F.weekofyear("date"))
        .withColumn("weekday", F.date_format("date", "E"))
        .dropDuplicates(["date", "store_id", "product_id"])
    )


def build_curated_sales(
    spark: SparkSession,
    sales_path: str,
    product_path: str,
    store_path: str,
) -> DataFrame:
    sales = standardize_sales(read_csv(spark, sales_path, SALES_SCHEMA))
    products = read_csv(spark, product_path)
    stores = read_csv(spark, store_path)

    return (
        sales.join(products, on="product_id", how="left")
        .join(stores, on="store_id", how="left")
        .select(
            "date",
            "year",
            "month",
            "weekofyear",
            "weekday",
            "store_id",
            "product_id",
            "category",
            "subcategory",
            "city",
            "store_type",
            "store_size",
            "sales_qty",
            "revenue",
            "stock_qty",
            "price",
            "avg_selling_price",
            "promo_type",
            "is_promo",
            "is_low_stock",
        )
    )


def write_outputs(df: DataFrame, output_dir: str) -> None:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    df.write.mode("overwrite").parquet(str(output_path / "curated_sales_parquet"))
    df.coalesce(1).write.mode("overwrite").option("header", True).csv(str(output_path / "tableau_ready_sales_csv"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Clean retail sales data for promotion analysis.")
    parser.add_argument("--sales-path", default="data/raw/retail_sales_data/sales.csv")
    parser.add_argument("--product-path", default="data/raw/retail_sales_data/product_hierarchy.csv")
    parser.add_argument("--store-path", default="data/raw/retail_sales_data/store_cities.csv")
    parser.add_argument("--output-dir", default="data/processed")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    spark = (
        SparkSession.builder.master("local[*]")
        .appName("retail-promotion-analysis")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )
    try:
        curated = build_curated_sales(
            spark=spark,
            sales_path=args.sales_path,
            product_path=args.product_path,
            store_path=args.store_path,
        )
        write_outputs(curated, args.output_dir)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Run PySpark tests and verify they pass**

Run:

```bash
pytest tests/test_clean_retail_sales.py -v
```

Expected: both tests PASS.

- [ ] **Step 7: Commit**

Run:

```bash
git add tests/conftest.py tests/fixtures/raw/sales_sample.csv tests/fixtures/raw/product_hierarchy_sample.csv tests/fixtures/raw/store_cities_sample.csv tests/test_clean_retail_sales.py src/spark/clean_retail_sales.py
git commit -m "feat: add pyspark retail cleaning pipeline"
```

Expected: commit succeeds.

## Task 5: Summary Tables For Tableau

**Files:**
- Modify: `src/spark/clean_retail_sales.py`
- Modify: `tests/test_clean_retail_sales.py`

- [ ] **Step 1: Add failing tests for summary tables**

Append to `tests/test_clean_retail_sales.py`:

```python
from src.spark.clean_retail_sales import build_promotion_summary


def test_build_promotion_summary_groups_by_category_and_promo_type(spark):
    fixture_dir = Path("tests/fixtures/raw")
    curated = build_curated_sales(
        spark=spark,
        sales_path=str(fixture_dir / "sales_sample.csv"),
        product_path=str(fixture_dir / "product_hierarchy_sample.csv"),
        store_path=str(fixture_dir / "store_cities_sample.csv"),
    )

    summary = build_promotion_summary(curated)

    assert {
        "category",
        "promo_type",
        "promo_days",
        "total_days",
        "total_revenue",
        "total_sales_qty",
        "avg_daily_revenue",
        "low_stock_days",
    }.issubset(set(summary.columns))
    assert summary.count() >= 2
```

- [ ] **Step 2: Run test and verify it fails**

Run:

```bash
pytest tests/test_clean_retail_sales.py::test_build_promotion_summary_groups_by_category_and_promo_type -v
```

Expected: FAIL because `build_promotion_summary` is not defined.

- [ ] **Step 3: Implement `build_promotion_summary` and export**

Add this function to `src/spark/clean_retail_sales.py` above `write_outputs`:

```python
def build_promotion_summary(curated_df: DataFrame) -> DataFrame:
    return (
        curated_df.groupBy("category", "promo_type")
        .agg(
            F.sum(F.when(F.col("is_promo"), F.lit(1)).otherwise(F.lit(0))).alias("promo_days"),
            F.count(F.lit(1)).alias("total_days"),
            F.sum("revenue").alias("total_revenue"),
            F.sum("sales_qty").alias("total_sales_qty"),
            F.avg("revenue").alias("avg_daily_revenue"),
            F.sum(F.when(F.col("is_low_stock"), F.lit(1)).otherwise(F.lit(0))).alias("low_stock_days"),
        )
        .withColumn("promo_day_share", F.col("promo_days") / F.col("total_days"))
        .orderBy(F.desc("total_revenue"))
    )
```

Replace `write_outputs` with:

```python
def write_outputs(df: DataFrame, output_dir: str) -> None:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    promotion_summary = build_promotion_summary(df)

    df.write.mode("overwrite").parquet(str(output_path / "curated_sales_parquet"))
    df.coalesce(1).write.mode("overwrite").option("header", True).csv(str(output_path / "tableau_ready_sales_csv"))
    promotion_summary.coalesce(1).write.mode("overwrite").option("header", True).csv(
        str(output_path / "tableau_promotion_summary_csv")
    )
```

- [ ] **Step 4: Run all tests**

Run:

```bash
pytest tests/test_clean_retail_sales.py tests/test_data_quality.py -v
```

Expected: all tests PASS.

- [ ] **Step 5: Commit**

Run:

```bash
git add src/spark/clean_retail_sales.py tests/test_clean_retail_sales.py
git commit -m "feat: add tableau promotion summary output"
```

Expected: commit succeeds.

## Task 6: EDA Script And Notebook Source

**Files:**
- Create: `notebooks/promotion_analysis.py`
- Create: `notebooks/promotion_analysis.ipynb`

- [ ] **Step 1: Create script-based EDA source**

Write `notebooks/promotion_analysis.py`:

```python
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


PROCESSED_DIR = Path("data/processed")
FIGURE_DIR = Path("tableau/screenshots")


def load_tableau_ready_csv(processed_dir: Path = PROCESSED_DIR) -> pd.DataFrame:
    csv_dirs = list((processed_dir / "tableau_ready_sales_csv").glob("part-*.csv"))
    if not csv_dirs:
        raise FileNotFoundError("Run src/spark/clean_retail_sales.py before EDA.")
    return pd.read_csv(csv_dirs[0], parse_dates=["date"])


def monthly_promotion_summary(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()
    data["month_start"] = data["date"].dt.to_period("M").dt.to_timestamp()
    return (
        data.groupby(["month_start", "is_promo"], as_index=False)
        .agg(revenue=("revenue", "sum"), sales_qty=("sales_qty", "sum"), low_stock_days=("is_low_stock", "sum"))
        .sort_values(["month_start", "is_promo"])
    )


def category_promotion_summary(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["category", "promo_type"], as_index=False)
        .agg(revenue=("revenue", "sum"), sales_qty=("sales_qty", "sum"), low_stock_days=("is_low_stock", "sum"))
        .sort_values("revenue", ascending=False)
    )


def save_monthly_trend_chart(summary: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=summary, x="month_start", y="revenue", hue="is_promo", marker="o")
    plt.title("促销与非促销销售额月度趋势")
    plt.xlabel("月份")
    plt.ylabel("销售额")
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()


def main() -> None:
    df = load_tableau_ready_csv()
    monthly = monthly_promotion_summary(df)
    category = category_promotion_summary(df)

    print("Rows:", len(df))
    print("Revenue:", round(float(df["revenue"].sum()), 2))
    print("Promotion revenue share:", round(float(df.loc[df["is_promo"] == True, "revenue"].sum() / df["revenue"].sum()), 4))
    print(category.head(10).to_string(index=False))

    save_monthly_trend_chart(monthly, FIGURE_DIR / "monthly_promotion_trend.png")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Create minimal notebook wrapper**

Create `notebooks/promotion_analysis.ipynb` with one markdown cell describing the business questions and one code cell that imports functions from `notebooks/promotion_analysis.py`. The first code cell must be:

```python
from promotion_analysis import (
    load_tableau_ready_csv,
    monthly_promotion_summary,
    category_promotion_summary,
    save_monthly_trend_chart,
)

df = load_tableau_ready_csv()
monthly = monthly_promotion_summary(df)
category = category_promotion_summary(df)

display(monthly.head())
display(category.head())
```

- [ ] **Step 3: Verify EDA script syntax**

Run:

```bash
python -m py_compile notebooks/promotion_analysis.py
```

Expected: command exits with code 0.

- [ ] **Step 4: Run EDA after processed data exists**

Run this after Task 4 or Task 5 has produced real processed data:

```bash
python notebooks/promotion_analysis.py
```

Expected: prints row count, revenue, promotion revenue share, top category rows, and writes `tableau/screenshots/monthly_promotion_trend.png`.

- [ ] **Step 5: Commit**

Run:

```bash
git add notebooks/promotion_analysis.py notebooks/promotion_analysis.ipynb
git commit -m "feat: add promotion analysis notebook source"
```

Expected: commit succeeds.

## Task 7: Tableau Design Guide And Workbook Checklist

**Files:**
- Create: `docs/tableau_design_guide.md`
- Create: `tableau/README.md`

- [ ] **Step 1: Create `docs/tableau_design_guide.md`**

Write:

```markdown
# Tableau 看板设计指南

## 总体风格

看板定位为面向业务负责人的经营分析报告，不使用默认图表堆叠。整体风格保持干净、克制、专业。

## 配色

- 背景：`#F7F8FA`
- 正文深色：`#1F2933`
- 次级文字：`#64748B`
- 促销强调色：`#E76F51`
- 非促销对照色：`#2A9D8F`
- 风险提示色：`#D62828`

## 字体与布局

- 页面标题：20-24pt，加粗
- 分区标题：12-14pt，加粗
- KPI 数字：20-28pt
- 图表正文：9-11pt
- 每页保留 24-32px 外边距
- 同一页面内图表间距保持一致

## 页面 1：经营总览

回答问题：整体销售表现如何，促销销售占比是否过高？

推荐组件：

- 顶部 KPI：销售额、销量、平均售价、促销销售占比
- 中部折线图：月度销售额趋势
- 左下条形图：品类销售贡献
- 右下条形图：城市或门店类型销售贡献

## 页面 2：促销效果

回答问题：哪些促销类型和品类组合最有效？

推荐组件：

- 促销类型对比条形图
- 品类 x 促销类型热力图
- 最优促销组合 Top 10
- 低效促销组合 Bottom 10

## 页面 3：商品与门店诊断

回答问题：哪些商品和门店存在低效促销或库存风险？

推荐组件：

- 城市 / 门店类型分层表现
- 高促销依赖商品列表
- 低库存风险商品列表
- 促销后销量回落分析

## 页面 4：经营建议

回答问题：下一轮促销资源如何分配？

推荐组件：

- 三条关键发现
- 三条行动建议
- 优先级矩阵：高销售提升 / 高库存风险 / 高促销依赖

## 交互要求

- 全局筛选器：时间范围、品类、城市 / 门店类型、促销类型
- Tooltip 必须解释指标口径
- 重点图表启用点击筛选联动
- README 截图优先展示页面 1 和页面 2
```

- [ ] **Step 2: Create `tableau/README.md`**

Write:

```markdown
# Tableau 交付说明

## 数据连接

Tableau 连接以下处理后数据：

```text
data/processed/tableau_ready_sales_csv/part-*.csv
data/processed/tableau_promotion_summary_csv/part-*.csv
```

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
```

- [ ] **Step 3: Verify docs**

Run:

```bash
python - <<'PY'
from pathlib import Path
for path in ["docs/tableau_design_guide.md", "tableau/README.md"]:
    text = Path(path).read_text(encoding="utf-8")
    assert "Tableau" in text
    assert "经营" in text
print("tableau docs ok")
PY
```

Expected: output includes `tableau docs ok`.

- [ ] **Step 4: Commit**

Run:

```bash
git add docs/tableau_design_guide.md tableau/README.md
git commit -m "docs: add tableau dashboard design guide"
```

Expected: commit succeeds.

## Task 8: Final README And Resume Story

**Files:**
- Modify: `README.md`
- Create: `docs/resume_project_description.md`

- [ ] **Step 1: Update `README.md` after analysis and Tableau screenshots exist**

Replace `README.md` with:

```markdown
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

### 经营总览

![经营总览](tableau/screenshots/business_overview.png)

### 促销效果

![促销效果](tableau/screenshots/promotion_effectiveness.png)

### 商品与门店诊断

![商品与门店诊断](tableau/screenshots/product_store_diagnosis.png)

### 经营建议

![经营建议](tableau/screenshots/business_recommendations.png)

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

```bash
python -m pip install -r requirements.txt
python src/spark/clean_retail_sales.py
python notebooks/promotion_analysis.py
pytest -v
```
```

- [ ] **Step 2: Create `docs/resume_project_description.md`**

Write:

```markdown
# 简历项目描述

## 简历版本

**新零售促销有效性与经营优化分析项目**

- 基于 Kaggle 零售销售数据，围绕促销是否有效、哪些商品 / 门店 / 促销类型表现更优、促销是否带来库存风险等问题，搭建销售与促销分析指标体系。
- 使用 PySpark 完成原始 CSV 数据读取、字段标准化、缺失值处理、重复值处理、销售表与商品 / 门店维表关联，并构建促销标记、促销销售占比、促销提升代理指标、低库存风险等衍生字段。
- 使用 Python 进行探索性分析和指标验证，从时间趋势、商品品类、城市 / 门店类型、促销类型等维度识别高效促销组合和低效投放场景。
- 使用 Tableau 制作经营总览、促销效果、商品与门店诊断、经营建议 4 页看板，通过统一配色、交互筛选和业务化标题提升展示效果。
- 输出促销资源分配建议：优先投入销售提升明显且库存风险可控的组合，减少高曝光低提升促销，并将促销计划与备货策略联动。

## 面试讲法

这个项目不是单纯做销售报表，而是从业务问题出发判断促销是否值得继续投入。我先用 PySpark 把销售、商品、门店和促销字段清洗成 date x store_id x product_id 粒度的宽表，再用 Python 验证销售趋势、促销占比和低库存风险。最后用 Tableau 做了四页看板，把整体经营表现、促销效果、商品门店诊断和经营建议串成一条完整业务故事。
```

- [ ] **Step 3: Verify README references screenshot paths**

Run:

```bash
python - <<'PY'
from pathlib import Path
readme = Path("README.md").read_text(encoding="utf-8")
required = [
    "tableau/screenshots/business_overview.png",
    "tableau/screenshots/promotion_effectiveness.png",
    "tableau/screenshots/product_store_diagnosis.png",
    "tableau/screenshots/business_recommendations.png",
]
for item in required:
    assert item in readme
print("readme screenshot paths ok")
PY
```

Expected: output includes `readme screenshot paths ok`.

- [ ] **Step 4: Commit**

Run:

```bash
git add README.md docs/resume_project_description.md
git commit -m "docs: add final portfolio readme and resume story"
```

Expected: commit succeeds.

## Task 9: End-To-End Verification

**Files:**
- Modify only if verification finds a concrete mismatch: `src/spark/clean_retail_sales.py`, `notebooks/promotion_analysis.py`, `README.md`, or docs touched above

- [ ] **Step 1: Install dependencies**

Run:

```bash
python -m pip install -r requirements.txt
```

Expected: dependencies install successfully.

- [ ] **Step 2: Run unit tests**

Run:

```bash
pytest -v
```

Expected: all tests PASS.

- [ ] **Step 3: Run PySpark pipeline on sample data**

Run:

```bash
python src/spark/clean_retail_sales.py --sales-path tests/fixtures/raw/sales_sample.csv --product-path tests/fixtures/raw/product_hierarchy_sample.csv --store-path tests/fixtures/raw/store_cities_sample.csv --output-dir data/processed/sample_run
```

Expected: command exits with code 0 and creates `data/processed/sample_run/curated_sales_parquet`, `data/processed/sample_run/tableau_ready_sales_csv`, and `data/processed/sample_run/tableau_promotion_summary_csv`.

- [ ] **Step 4: Run PySpark pipeline on real Kaggle data**

Run after downloading the Kaggle files:

```bash
python src/spark/clean_retail_sales.py --sales-path data/raw/retail_sales_data/sales.csv --product-path data/raw/retail_sales_data/product_hierarchy.csv --store-path data/raw/retail_sales_data/store_cities.csv --output-dir data/processed
```

Expected: command exits with code 0 and creates Tableau-ready outputs under `data/processed/`.

- [ ] **Step 5: Run EDA script**

Run:

```bash
python notebooks/promotion_analysis.py
```

Expected: prints row count, total revenue, promotion revenue share, and writes `tableau/screenshots/monthly_promotion_trend.png`.

- [ ] **Step 6: Manual Tableau verification**

Open Tableau and verify:

```text
1. Connect to data/processed/tableau_ready_sales_csv/part-*.csv.
2. Build the four dashboard pages described in docs/tableau_design_guide.md.
3. Export screenshots to tableau/screenshots/.
4. Confirm README image links render locally.
```

Expected: four final dashboard screenshots exist:

```text
tableau/screenshots/business_overview.png
tableau/screenshots/promotion_effectiveness.png
tableau/screenshots/product_store_diagnosis.png
tableau/screenshots/business_recommendations.png
```

- [ ] **Step 7: Commit final verification fixes**

Run if files changed during verification:

```bash
git add README.md docs tableau notebooks src tests
git commit -m "chore: finalize retail promotion analysis project"
```

Expected: commit succeeds when there are changes. If `git status --short` is empty, skip the commit.

## Self-Review

- Spec coverage: covered dataset acquisition, PySpark cleaning, data quality, EDA, Tableau design, README, resume description, and verification.
- Unfinished-marker scan: no unfinished markers or undefined future work remains in the plan.
- Type consistency: functions referenced in tests match planned implementations: `check_required_columns`, `duplicate_key_count`, `null_report`, `require_non_negative`, `build_curated_sales`, and `build_promotion_summary`.
