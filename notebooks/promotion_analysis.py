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
