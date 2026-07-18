"""Exploratory analysis helpers (returning data, not plots)."""
from __future__ import annotations

import pandas as pd

from .preprocessing import aggregate_by, aggregate_yearly


def yearly_trend(df: pd.DataFrame) -> pd.DataFrame:
    return aggregate_yearly(df)


def gender_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    return aggregate_by(df, ["year", "gender"])


def age_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    return aggregate_by(df, ["year", "age_group"])


def division_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    return aggregate_by(df, ["year", "division"])


def top_divisions(df: pd.DataFrame, year: int | None = None, n: int = 5) -> pd.DataFrame:
    target = df if year is None else df[df["year"] == year]
    grouped = aggregate_by(target, ["division"])
    return grouped.sort_values("suicide_rate", ascending=False).head(n)


def yoy_growth(df: pd.DataFrame) -> pd.DataFrame:
    """Year-over-year growth in national suicide rate."""
    yearly = aggregate_yearly(df).sort_values("year")
    yearly["yoy_change"] = yearly["suicide_rate"].pct_change() * 100
    yearly["yoy_change"] = yearly["yoy_change"].round(2)
    return yearly


def summary_stats(df: pd.DataFrame) -> dict:
    yearly = aggregate_yearly(df)
    latest_year = int(yearly["year"].max())
    earliest_year = int(yearly["year"].min())
    latest_rate = float(yearly.loc[yearly["year"] == latest_year, "suicide_rate"].iloc[0])
    earliest_rate = float(yearly.loc[yearly["year"] == earliest_year, "suicide_rate"].iloc[0])
    overall_change = ((latest_rate - earliest_rate) / earliest_rate * 100) if earliest_rate else 0.0

    peak_row = yearly.loc[yearly["suicide_rate"].idxmax()]
    return {
        "earliest_year": earliest_year,
        "latest_year": latest_year,
        "latest_rate": round(latest_rate, 2),
        "earliest_rate": round(earliest_rate, 2),
        "overall_change_pct": round(overall_change, 2),
        "peak_year": int(peak_row["year"]),
        "peak_rate": round(float(peak_row["suicide_rate"]), 2),
        "total_records": len(df),
    }
