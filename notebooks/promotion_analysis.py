from __future__ import annotations

from collections.abc import Iterator
import os
from pathlib import Path

MPLCONFIG_DIR = Path("data/processed/.matplotlib-cache")
MPLCONFIG_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPLCONFIG_DIR))

import matplotlib.pyplot as plt
import matplotlib.font_manager as font_manager
import pandas as pd
import seaborn as sns


PROCESSED_DIR = Path("data/processed")
FIGURE_DIR = Path("tableau/screenshots")
CHUNK_SIZE = 500_000


def load_tableau_ready_csv(processed_dir: Path = PROCESSED_DIR) -> pd.DataFrame:
    csv_dirs = list((processed_dir / "tableau_ready_sales_csv").glob("part-*.csv"))
    if not csv_dirs:
        raise FileNotFoundError("Run src/spark/clean_retail_sales.py before EDA.")
    return pd.read_csv(csv_dirs[0], parse_dates=["date"])


def iter_tableau_ready_chunks(
    processed_dir: Path = PROCESSED_DIR,
    chunksize: int = CHUNK_SIZE,
) -> Iterator[pd.DataFrame]:
    csv_paths = sorted((processed_dir / "tableau_ready_sales_csv").glob("part-*.csv"))
    if not csv_paths:
        raise FileNotFoundError("Run src/spark/clean_retail_sales.py before EDA.")

    usecols = ["date", "category", "promo_type", "revenue", "sales_qty", "is_low_stock", "is_promo"]
    dtype = {
        "category": "string",
        "promo_type": "string",
        "revenue": "float64",
        "sales_qty": "float64",
        "is_low_stock": "string",
        "is_promo": "string",
    }
    for csv_path in csv_paths:
        yield from pd.read_csv(csv_path, usecols=usecols, dtype=dtype, parse_dates=["date"], chunksize=chunksize)


def normalize_boolean(series: pd.Series) -> pd.Series:
    if series.dtype == bool:
        return series
    return series.astype(str).str.lower().isin(["true", "1", "yes"])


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


def build_chunked_summaries(processed_dir: Path = PROCESSED_DIR) -> tuple[pd.DataFrame, pd.DataFrame, int, float]:
    monthly_parts = []
    category_parts = []
    total_rows = 0
    total_revenue = 0.0

    for chunk in iter_tableau_ready_chunks(processed_dir):
        chunk["is_promo"] = normalize_boolean(chunk["is_promo"])
        chunk["is_low_stock"] = normalize_boolean(chunk["is_low_stock"])
        total_rows += len(chunk)
        total_revenue += float(chunk["revenue"].sum())
        monthly_parts.append(monthly_promotion_summary(chunk))
        category_parts.append(category_promotion_summary(chunk))

    monthly = (
        pd.concat(monthly_parts, ignore_index=True)
        .groupby(["month_start", "is_promo"], as_index=False)
        .agg(revenue=("revenue", "sum"), sales_qty=("sales_qty", "sum"), low_stock_days=("low_stock_days", "sum"))
        .sort_values(["month_start", "is_promo"])
    )
    category = (
        pd.concat(category_parts, ignore_index=True)
        .groupby(["category", "promo_type"], as_index=False)
        .agg(revenue=("revenue", "sum"), sales_qty=("sales_qty", "sum"), low_stock_days=("low_stock_days", "sum"))
        .sort_values("revenue", ascending=False)
    )
    return monthly, category, total_rows, total_revenue


def save_monthly_trend_chart(summary: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    available_fonts = {font.name for font in font_manager.fontManager.ttflist}
    for font_name in ["Heiti TC", "Songti SC", "Arial Unicode MS"]:
        if font_name in available_fonts:
            plt.rcParams["font.family"] = font_name
            break
    plt.rcParams["axes.unicode_minus"] = False
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=summary, x="month_start", y="revenue", hue="is_promo", marker="o")
    plt.title("促销与非促销销售额月度趋势")
    plt.xlabel("月份")
    plt.ylabel("销售额")
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()


def main() -> None:
    monthly, category, total_rows, total_revenue = build_chunked_summaries()
    promo_revenue = monthly.loc[monthly["is_promo"] == True, "revenue"].sum()

    print("Rows:", total_rows)
    print("Revenue:", round(total_revenue, 2))
    print("Promotion revenue share:", round(float(promo_revenue / total_revenue), 4))
    print(category.head(10).to_string(index=False))

    save_monthly_trend_chart(monthly, FIGURE_DIR / "monthly_promotion_trend.png")


if __name__ == "__main__":
    main()
