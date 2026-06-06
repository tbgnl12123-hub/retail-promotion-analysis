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
