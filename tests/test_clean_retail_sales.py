from pathlib import Path

from src.spark.clean_retail_sales import build_curated_sales, build_promotion_summary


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
