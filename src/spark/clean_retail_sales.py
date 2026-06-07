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
        .distinct()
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


def write_outputs(df: DataFrame, output_dir: str) -> None:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    promotion_summary = build_promotion_summary(df)

    df.write.mode("overwrite").parquet(str(output_path / "curated_sales_parquet"))
    df.coalesce(1).write.mode("overwrite").option("header", True).csv(str(output_path / "tableau_ready_sales_csv"))
    promotion_summary.coalesce(1).write.mode("overwrite").option("header", True).csv(
        str(output_path / "tableau_promotion_summary_csv")
    )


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
