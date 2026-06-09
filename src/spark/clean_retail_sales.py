from __future__ import annotations

import argparse
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql import types as T


def read_csv(spark: SparkSession, path: str, schema: T.StructType | None = None) -> DataFrame:
    reader = spark.read.option("header", True)
    if schema is not None:
        reader = reader.schema(schema)
    else:
        reader = reader.option("inferSchema", True)
    return reader.csv(path)


def rename_if_present(df: DataFrame, source: str, target: str) -> DataFrame:
    if source in df.columns and target not in df.columns:
        return df.withColumnRenamed(source, target)
    return df


def cast_if_present(df: DataFrame, column: str, data_type: str) -> DataFrame:
    if column in df.columns:
        return df.withColumn(column, F.col(column).cast(data_type))
    return df


def ensure_column(df: DataFrame, column: str, value: F.Column) -> DataFrame:
    if column not in df.columns:
        return df.withColumn(column, value)
    return df


def non_empty(column: str) -> F.Column:
    return F.col(column).isNotNull() & (F.trim(F.col(column).cast("string")) != "")


def standardize_products(products_df: DataFrame) -> DataFrame:
    df = products_df
    df = rename_if_present(df, "hierarchy1_id", "category")
    df = rename_if_present(df, "hierarchy2_id", "subcategory")
    return df


def standardize_stores(stores_df: DataFrame) -> DataFrame:
    df = stores_df
    df = rename_if_present(df, "city_id", "city")
    df = rename_if_present(df, "storetype_id", "store_type")
    df = cast_if_present(df, "store_size", "int")
    return df


def standardize_sales(sales_df: DataFrame) -> DataFrame:
    df = sales_df
    df = rename_if_present(df, "sales", "sales_qty")
    df = rename_if_present(df, "stock", "stock_qty")
    for column in ("sales_qty", "revenue", "stock_qty", "price", "promo_discount_2"):
        df = cast_if_present(df, column, "double")

    raw_evidence_columns = ["promo_bin_1", "promo_bin_2", "promo_discount_2", "promo_discount_type_2"]
    has_raw_promo_evidence = any(column in df.columns for column in raw_evidence_columns)

    if "promo_type" not in df.columns:
        promo_columns = [column for column in ("promo_type_1", "promo_type_2") if column in df.columns]
        if promo_columns:
            promo_values = []
            if has_raw_promo_evidence and "promo_type_1" in df.columns and "promo_bin_1" in df.columns:
                promo_values.append(F.when(non_empty("promo_bin_1"), F.trim(F.col("promo_type_1"))))
            if has_raw_promo_evidence and "promo_type_2" in df.columns:
                channel_2_evidence = F.lit(False)
                for column in ("promo_bin_2", "promo_discount_2", "promo_discount_type_2"):
                    if column in df.columns:
                        channel_2_evidence = channel_2_evidence | non_empty(column)
                promo_values.append(F.when(channel_2_evidence, F.trim(F.col("promo_type_2"))))
            if not promo_values:
                promo_values = [
                    F.when(non_empty(column), F.trim(F.col(column)))
                    for column in promo_columns
                ]
            df = df.withColumn(
                "promo_type",
                F.coalesce(*promo_values),
            )
        else:
            df = df.withColumn("promo_type", F.lit("none"))

    raw_promo_columns = [column for column in ("promo_type_1", "promo_type_2") if column in df.columns]
    if has_raw_promo_evidence and raw_promo_columns:
        raw_promo_values = []
        if "promo_type_1" in df.columns and "promo_bin_1" in df.columns:
            raw_promo_values.append(F.when(non_empty("promo_bin_1"), F.trim(F.col("promo_type_1"))))
        if "promo_type_2" in df.columns:
            channel_2_evidence = F.lit(False)
            for column in ("promo_bin_2", "promo_discount_2", "promo_discount_type_2"):
                if column in df.columns:
                    channel_2_evidence = channel_2_evidence | non_empty(column)
            raw_promo_values.append(F.when(channel_2_evidence, F.trim(F.col("promo_type_2"))))
        df = df.withColumn(
            "promo_type_combined",
            F.array_join(F.array_distinct(F.array(*raw_promo_values)), "+"),
        )
    else:
        df = df.withColumn("promo_type_combined", F.col("promo_type"))

    for column in ("promo_bin_1", "promo_bin_2", "promo_discount_2", "promo_discount_type_2"):
        df = ensure_column(df, column, F.lit(None))

    return (
        df.withColumn("date", F.to_date("date"))
        .withColumn("promo_type", F.trim(F.col("promo_type")))
        .withColumn(
            "promo_type",
            F.when(
                F.col("promo_type").isNull() | (F.col("promo_type") == ""),
                F.lit("none"),
            ).otherwise(F.col("promo_type")),
        )
        .withColumn("promo_type_combined", F.trim(F.col("promo_type_combined")))
        .withColumn(
            "promo_type_combined",
            F.when(
                F.col("promo_type_combined").isNull() | (F.col("promo_type_combined") == ""),
                F.lit("none"),
            ).otherwise(F.col("promo_type_combined")),
        )
        .withColumn("is_promo", F.col("promo_type") != F.lit("none"))
        .withColumn(
            "avg_selling_price",
            F.when(F.col("sales_qty") > 0, F.col("revenue") / F.col("sales_qty")).otherwise(
                F.lit(None).cast("double")
            ),
        )
        .withColumn("is_low_stock", F.col("stock_qty") <= F.lit(10))
        .withColumn("year", F.year("date"))
        .withColumn("month", F.month("date"))
        .withColumn("weekofyear", F.weekofyear("date"))
        .withColumn("weekday", F.date_format("date", "E"))
    )


def build_curated_sales(
    spark: SparkSession,
    sales_path: str,
    product_path: str,
    store_path: str,
) -> DataFrame:
    sales = standardize_sales(read_csv(spark, sales_path))
    products = standardize_products(read_csv(spark, product_path))
    stores = standardize_stores(read_csv(spark, store_path))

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
            "promo_type_combined",
            "promo_bin_1",
            "promo_bin_2",
            "promo_discount_2",
            "promo_discount_type_2",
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
    df.write.mode("overwrite").option("header", True).csv(str(output_path / "tableau_ready_sales_csv"))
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
        SparkSession.builder.master("local[4]")
        .appName("retail-promotion-analysis")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.driver.memory", "4g")
        .config("spark.sql.shuffle.partitions", "8")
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
