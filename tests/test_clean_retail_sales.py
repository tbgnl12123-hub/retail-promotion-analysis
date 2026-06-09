from pathlib import Path

from src.spark.clean_retail_sales import build_curated_sales, build_promotion_summary, standardize_sales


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
        "promo_type_combined",
        "promo_bin_1",
        "promo_bin_2",
        "promo_discount_2",
        "promo_discount_type_2",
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


def test_build_curated_sales_supports_real_kaggle_schema(spark):
    fixture_dir = Path("tests/fixtures/raw")

    rows = (
        build_curated_sales(
            spark=spark,
            sales_path=str(fixture_dir / "real_schema_sales_sample.csv"),
            product_path=str(fixture_dir / "real_schema_product_hierarchy_sample.csv"),
            store_path=str(fixture_dir / "real_schema_store_cities_sample.csv"),
        )
        .select(
            "date",
            "product_id",
            "store_id",
            "sales_qty",
            "stock_qty",
            "promo_type",
            "promo_type_combined",
            "promo_bin_1",
            "promo_discount_2",
            "promo_discount_type_2",
            "is_promo",
            "category",
            "subcategory",
            "city",
            "store_type",
        )
        .orderBy("product_id", "date")
        .collect()
    )

    assert rows[0]["product_id"] == "P0001"
    assert rows[0]["store_id"] == "S0002"
    assert rows[0]["sales_qty"] == 2.0
    assert rows[0]["stock_qty"] == 8.0
    assert rows[0]["promo_type"] == "PR14"
    assert rows[0]["promo_type_combined"] == "PR14"
    assert rows[0]["promo_bin_1"] == "low"
    assert rows[0]["is_promo"] is True
    assert rows[0]["category"] == "H00"
    assert rows[0]["subcategory"] == "H0004"
    assert rows[0]["city"] == "C013"
    assert rows[0]["store_type"] == "ST04"
    assert rows[1]["promo_type"] == "none"
    assert rows[1]["promo_type_combined"] == "none"
    assert rows[1]["is_promo"] is False
    assert rows[2]["promo_type"] == "PR05"
    assert rows[2]["promo_type_combined"] == "PR05"
    assert rows[2]["promo_discount_2"] == 10.0
    assert rows[2]["promo_discount_type_2"] == "percent"
    assert rows[2]["is_promo"] is True


def test_standardize_sales_preserves_rows_for_quality_audits(spark):
    raw = spark.createDataFrame(
        [
            {
                "date": "2017-01-02",
                "product_id": "P0001",
                "store_id": "S0002",
                "sales": 2.0,
                "revenue": 10.0,
                "stock": 8.0,
                "price": 5.0,
                "promo_type_1": "PR14",
                "promo_type_2": "PR03",
            },
            {
                "date": "2017-01-02",
                "product_id": "P0001",
                "store_id": "S0002",
                "sales": 2.0,
                "revenue": 10.0,
                "stock": 8.0,
                "price": 5.0,
                "promo_type_1": "PR14",
                "promo_type_2": "PR03",
            },
        ]
    )

    assert standardize_sales(raw).count() == 2
