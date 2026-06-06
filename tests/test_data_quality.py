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
