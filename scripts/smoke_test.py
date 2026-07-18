"""Quick smoke test — runs the full pipeline once without the dashboard.

Usage:
    .\.venv\Scripts\python.exe scripts\smoke_test.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.data_loader import load_processed_data
from src.eda import summary_stats, top_divisions, yearly_trend
from src.models.classifier import predict_risk, train_classifier
from src.models.clustering import cluster_divisions
from src.models.forecasting import forecast


def main() -> None:
    print(">> Loading processed dataset...")
    df = load_processed_data()
    print(f"   shape: {df.shape}")
    print(f"   years: {df['year'].min()} → {df['year'].max()}")

    print("\n>> Summary stats")
    for k, v in summary_stats(df).items():
        print(f"   {k}: {v}")

    print("\n>> Yearly trend (head)")
    print(yearly_trend(df).head())

    print("\n>> Top divisions (latest year)")
    print(top_divisions(df, n=5))

    print("\n>> Forecast (Prophet, 5y)")
    fr = forecast(df, method="prophet", horizon=5)
    print(f"   trend: {fr.trend}")
    print(fr.forecast)

    print("\n>> Forecast (ARIMA, 5y)")
    fa = forecast(df, method="arima", horizon=5)
    print(f"   trend: {fa.trend}")
    print(fa.forecast)

    print("\n>> Risk clustering")
    cl = cluster_divisions(df)
    print(cl.assignments[["division", "risk_level", "avg_rate"]])

    print("\n>> Risk classifier")
    cls = train_classifier(df)
    print(f"   accuracy: {cls.accuracy:.3f}")
    print(cls.feature_importance.head())

    sample = {
        "year": 2024,
        "division": "Dhaka",
        "gender": "male",
        "age_group": "25-34",
        "population": 5_000_000,
        "gdp_per_capita": 2500.0,
        "unemployment_rate": 4.5,
        "literacy_rate": 75.0,
    }
    pred = predict_risk(cls, sample)
    print(f"\n   sample prediction: {pred}")

    print("\n[OK] All modules working.")


if __name__ == "__main__":
    main()
