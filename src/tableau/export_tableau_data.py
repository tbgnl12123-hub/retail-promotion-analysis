from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pandas as pd


PROCESSED_DIR = Path("data/processed")
TABLEAU_DATA_DIR = Path("tableau/data")
CHUNK_SIZE = 500_000


def normalize_boolean(series: pd.Series) -> pd.Series:
    if series.dtype == bool:
        return series
    return series.astype(str).str.lower().isin(["true", "1", "yes"])


def iter_curated_chunks(
    processed_dir: Path = PROCESSED_DIR,
    chunksize: int = CHUNK_SIZE,
) -> Iterator[pd.DataFrame]:
    csv_paths = sorted((processed_dir / "tableau_ready_sales_csv").glob("part-*.csv"))
    if not csv_paths:
        raise FileNotFoundError("Run src/spark/clean_retail_sales.py before exporting Tableau data.")

    usecols = [
        "date",
        "category",
        "subcategory",
        "city",
        "store_type",
        "promo_type",
        "promo_type_combined",
        "promo_bin_1",
        "promo_discount_2",
        "is_promo",
        "is_low_stock",
        "revenue",
        "sales_qty",
        "avg_selling_price",
    ]
    dtype = {
        "category": "string",
        "subcategory": "string",
        "city": "string",
        "store_type": "string",
        "promo_type": "string",
        "promo_type_combined": "string",
        "promo_bin_1": "string",
        "promo_discount_2": "float64",
        "is_promo": "string",
        "is_low_stock": "string",
        "revenue": "float64",
        "sales_qty": "float64",
        "avg_selling_price": "float64",
    }
    for csv_path in csv_paths:
        for chunk in pd.read_csv(csv_path, usecols=usecols, dtype=dtype, parse_dates=["date"], chunksize=chunksize):
            chunk["is_promo"] = normalize_boolean(chunk["is_promo"])
            chunk["is_low_stock"] = normalize_boolean(chunk["is_low_stock"])
            yield chunk


def aggregate_kpis(df: pd.DataFrame) -> pd.DataFrame:
    total_revenue = float(df["revenue"].sum())
    promotion_revenue = float(df.loc[df["is_promo"], "revenue"].sum())
    total_sales_qty = float(df["sales_qty"].sum())
    return pd.DataFrame(
        [
            {
                "total_rows": int(len(df)),
                "total_revenue": total_revenue,
                "total_sales_qty": total_sales_qty,
                "promotion_revenue": promotion_revenue,
                "promotion_revenue_share": promotion_revenue / total_revenue if total_revenue else 0.0,
                "low_stock_days": int(df["is_low_stock"].sum()),
                "low_stock_rate": float(df["is_low_stock"].mean()) if len(df) else 0.0,
                "avg_selling_price": total_revenue / total_sales_qty if total_sales_qty else 0.0,
            }
        ]
    )


def aggregate_monthly(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()
    data["month_start"] = data["date"].dt.to_period("M").dt.to_timestamp().dt.strftime("%Y-%m-%d")
    return (
        data.groupby(["month_start", "is_promo"], as_index=False)
        .agg(
            rows=("revenue", "size"),
            revenue=("revenue", "sum"),
            sales_qty=("sales_qty", "sum"),
            avg_selling_price=("avg_selling_price", "mean"),
            low_stock_days=("is_low_stock", "sum"),
        )
        .assign(low_stock_rate=lambda frame: frame["low_stock_days"] / frame["rows"])
        .sort_values(["month_start", "is_promo"])
    )


def aggregate_promotion_effectiveness(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["category", "promo_type"], as_index=False)
        .agg(
            rows=("revenue", "size"),
            revenue=("revenue", "sum"),
            sales_qty=("sales_qty", "sum"),
            avg_daily_revenue=("revenue", "mean"),
            avg_selling_price=("avg_selling_price", "mean"),
            low_stock_days=("is_low_stock", "sum"),
        )
        .assign(low_stock_rate=lambda frame: frame["low_stock_days"] / frame["rows"])
        .sort_values("revenue", ascending=False)
    )


def aggregate_category_store(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["category", "store_type", "is_promo"], as_index=False)
        .agg(
            rows=("revenue", "size"),
            revenue=("revenue", "sum"),
            sales_qty=("sales_qty", "sum"),
            avg_daily_revenue=("revenue", "mean"),
            low_stock_days=("is_low_stock", "sum"),
        )
        .assign(low_stock_rate=lambda frame: frame["low_stock_days"] / frame["rows"])
        .sort_values("revenue", ascending=False)
    )


def combine_grouped(parts: list[pd.DataFrame], keys: list[str]) -> pd.DataFrame:
    combined = pd.concat(parts, ignore_index=True)
    numeric_columns = [column for column in combined.columns if column not in keys]
    grouped = combined.groupby(keys, as_index=False)[numeric_columns].sum()
    if "avg_daily_revenue" in grouped.columns and "rows" in grouped.columns:
        grouped["avg_daily_revenue"] = grouped["revenue"] / grouped["rows"]
    if "avg_selling_price" in grouped.columns and "sales_qty" in grouped.columns:
        grouped["avg_selling_price"] = grouped["revenue"] / grouped["sales_qty"].replace(0, pd.NA)
    if "low_stock_days" in grouped.columns and "rows" in grouped.columns:
        grouped["low_stock_rate"] = grouped["low_stock_days"] / grouped["rows"]
    return grouped


def build_recommendation_matrix(category_store: pd.DataFrame) -> pd.DataFrame:
    promo_rows = category_store[category_store["is_promo"] == True].copy()
    if promo_rows.empty:
        return pd.DataFrame(
            columns=[
                "category",
                "store_type",
                "revenue",
                "sales_qty",
                "low_stock_rate",
                "priority_score",
                "recommended_action",
            ]
        )

    revenue_rank = promo_rows["revenue"].rank(pct=True)
    risk_rank = promo_rows["low_stock_rate"].rank(pct=True)
    promo_rows["priority_score"] = (revenue_rank * 0.7 + (1 - risk_rank) * 0.3).round(4)
    promo_rows["recommended_action"] = "观察优化"
    promo_rows.loc[(promo_rows["priority_score"] >= 0.75) & (promo_rows["low_stock_rate"] <= 0.55), "recommended_action"] = "优先投入"
    promo_rows.loc[promo_rows["low_stock_rate"] > 0.65, "recommended_action"] = "谨慎投放"
    return promo_rows[
        [
            "category",
            "store_type",
            "revenue",
            "sales_qty",
            "low_stock_rate",
            "priority_score",
            "recommended_action",
        ]
    ].sort_values(["recommended_action", "priority_score", "revenue"], ascending=[True, False, False])


def export_tableau_data(
    processed_dir: Path = PROCESSED_DIR,
    output_dir: Path = TABLEAU_DATA_DIR,
) -> dict[str, pd.DataFrame]:
    output_dir.mkdir(parents=True, exist_ok=True)

    kpi_parts: list[pd.DataFrame] = []
    monthly_parts: list[pd.DataFrame] = []
    promotion_parts: list[pd.DataFrame] = []
    category_store_parts: list[pd.DataFrame] = []

    for chunk in iter_curated_chunks(processed_dir):
        kpi_parts.append(aggregate_kpis(chunk))
        monthly_parts.append(aggregate_monthly(chunk))
        promotion_parts.append(aggregate_promotion_effectiveness(chunk))
        category_store_parts.append(aggregate_category_store(chunk))

    kpi_raw = pd.concat(kpi_parts, ignore_index=True)
    total_revenue = float(kpi_raw["total_revenue"].sum())
    total_sales_qty = float(kpi_raw["total_sales_qty"].sum())
    total_rows = int(kpi_raw["total_rows"].sum())
    kpi_summary = pd.DataFrame(
        [
            {
                "total_rows": total_rows,
                "total_revenue": total_revenue,
                "total_sales_qty": total_sales_qty,
                "promotion_revenue": float(kpi_raw["promotion_revenue"].sum()),
                "promotion_revenue_share": float(kpi_raw["promotion_revenue"].sum()) / total_revenue,
                "low_stock_days": int(kpi_raw["low_stock_days"].sum()),
                "low_stock_rate": float(kpi_raw["low_stock_days"].sum()) / total_rows,
                "avg_selling_price": total_revenue / total_sales_qty,
            }
        ]
    )
    monthly = combine_grouped(monthly_parts, ["month_start", "is_promo"]).sort_values(["month_start", "is_promo"])
    promotion = combine_grouped(promotion_parts, ["category", "promo_type"]).sort_values("revenue", ascending=False)
    category_store = combine_grouped(category_store_parts, ["category", "store_type", "is_promo"]).sort_values(
        "revenue", ascending=False
    )
    recommendation = build_recommendation_matrix(category_store)

    outputs = {
        "kpi_summary": kpi_summary,
        "monthly_trend": monthly,
        "promotion_effectiveness": promotion,
        "category_store_diagnosis": category_store,
        "recommendation_matrix": recommendation,
    }
    for name, frame in outputs.items():
        frame.to_csv(output_dir / f"{name}.csv", index=False)
    return outputs


def main() -> None:
    outputs = export_tableau_data()
    for name, frame in outputs.items():
        print(f"{name}: {len(frame)} rows")


if __name__ == "__main__":
    main()
