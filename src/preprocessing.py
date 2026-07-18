"""Preprocessing and feature engineering."""
from __future__ import annotations

import pandas as pd

from . import config
from .data_loader import load_raw_data


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning — types, missing values, deduping."""
    df = df.copy()

    # Type coercion
    df["year"] = df["year"].astype(int)
    for col in ("suicide_count", "population"):
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
    for col in ("gdp_per_capita", "unemployment_rate", "literacy_rate"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["division"] = df["division"].astype(str).str.strip().str.title()
    df["gender"] = df["gender"].astype(str).str.strip().str.lower()
    df["age_group"] = df["age_group"].astype(str).str.strip()

    # Preserve projected flag if the source provided one
    if "is_projected" in df.columns:
        df["is_projected"] = df["is_projected"].astype(bool)
    else:
        df["is_projected"] = False

    # Drop duplicates
    df = df.drop_duplicates(
        subset=["year", "division", "gender", "age_group"], keep="last"
    )

    # Drop rows where population is zero (would explode rate calc)
    df = df[df["population"] > 0]

    return df.reset_index(drop=True)


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Engineer suicide rate (per 100k) and helper columns."""
    df = df.copy()
    df["suicide_rate"] = (df["suicide_count"] / df["population"]) * 100_000
    df["suicide_rate"] = df["suicide_rate"].round(3)

    # Decade bucket
    df["decade"] = (df["year"] // 10 * 10).astype(int)

    return df


def build_processed_dataset(*, force_refresh: bool = False) -> pd.DataFrame:
    """Pipeline: load raw, clean, engineer, save."""
    config.ensure_directories()
    raw = load_raw_data(force_refresh=force_refresh)
    cleaned = clean(raw)
    featured = add_features(cleaned)

    out_path = config.PROCESSED_DATA_DIR / config.PROCESSED_DATASET
    featured.to_csv(out_path, index=False)
    return featured


# ---------------------------------------------------------------------------
# Aggregations used across analysis & dashboard
# ---------------------------------------------------------------------------
def aggregate_yearly(df: pd.DataFrame) -> pd.DataFrame:
    """National-level yearly suicide rate."""
    grouped = df.groupby("year", as_index=False).agg(
        suicide_count=("suicide_count", "sum"),
        population=("population", "sum"),
    )
    grouped["suicide_rate"] = (
        grouped["suicide_count"] / grouped["population"] * 100_000
    ).round(3)
    return grouped


def aggregate_by(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    """Generic aggregator that recomputes rate from totals."""
    grouped = df.groupby(group_cols, as_index=False).agg(
        suicide_count=("suicide_count", "sum"),
        population=("population", "sum"),
    )
    grouped["suicide_rate"] = (
        grouped["suicide_count"] / grouped["population"] * 100_000
    ).round(3)
    return grouped
