import pandas as pd

from src.tableau.export_tableau_data import (
    aggregate_category_store,
    aggregate_kpis,
    aggregate_monthly,
    build_recommendation_matrix,
)


def sample_curated_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2017-01-01", "2017-01-02", "2017-02-01", "2017-02-02"]),
            "category": ["H00", "H00", "H01", "H01"],
            "store_type": ["ST01", "ST01", "ST02", "ST02"],
            "promo_type": ["PR05", "none", "PR10", "none"],
            "is_promo": [True, False, True, False],
            "is_low_stock": [False, True, True, False],
            "revenue": [100.0, 50.0, 80.0, 20.0],
            "sales_qty": [10.0, 5.0, 8.0, 2.0],
            "avg_selling_price": [10.0, 10.0, 10.0, 10.0],
        }
    )


def test_aggregate_kpis_calculates_core_portfolio_metrics():
    result = aggregate_kpis(sample_curated_data())

    assert int(result.loc[0, "total_rows"]) == 4
    assert result.loc[0, "total_revenue"] == 250.0
    assert result.loc[0, "promotion_revenue_share"] == 0.72
    assert result.loc[0, "low_stock_rate"] == 0.5


def test_aggregate_monthly_groups_by_month_and_promotion_flag():
    result = aggregate_monthly(sample_curated_data())

    january_promo = result[(result["month_start"] == "2017-01-01") & (result["is_promo"] == True)].iloc[0]
    january_non_promo = result[(result["month_start"] == "2017-01-01") & (result["is_promo"] == False)].iloc[0]

    assert january_promo["revenue"] == 100.0
    assert january_non_promo["revenue"] == 50.0
    assert january_promo["low_stock_rate"] == 0.0
    assert january_non_promo["low_stock_rate"] == 1.0


def test_build_recommendation_matrix_assigns_action_labels():
    category_store = aggregate_category_store(sample_curated_data())

    result = build_recommendation_matrix(category_store)

    actions = set(result["recommended_action"])
    assert "优先投入" in actions
    assert "谨慎投放" in actions
