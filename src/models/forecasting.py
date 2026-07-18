"""Time-series forecasting models.

Provides three approaches for forecasting national suicide rate:
  - Prophet (additive, robust default)
  - ARIMA (statistical baseline)
  - LSTM (deep learning, GPU-aware via TensorFlow)
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd

from .. import config


@dataclass
class ForecastResult:
    history: pd.DataFrame      # columns: year, suicide_rate
    forecast: pd.DataFrame     # columns: year, predicted_rate, lower, upper
    model_name: str
    trend: Literal["increasing", "decreasing", "stable"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _trend_label(values: np.ndarray) -> str:
    if len(values) < 2:
        return "stable"
    slope = np.polyfit(np.arange(len(values)), values, 1)[0]
    if slope > 0.05:
        return "increasing"
    if slope < -0.05:
        return "decreasing"
    return "stable"


def _to_yearly_series(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate raw dataset → national yearly suicide rate."""
    grouped = df.groupby("year", as_index=False).agg(
        suicide_count=("suicide_count", "sum"),
        population=("population", "sum"),
    )
    grouped["suicide_rate"] = (
        grouped["suicide_count"] / grouped["population"] * 100_000
    ).round(3)
    return grouped[["year", "suicide_rate"]].sort_values("year").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Prophet
# ---------------------------------------------------------------------------
def forecast_prophet(
    df: pd.DataFrame,
    horizon: int = config.FORECAST_HORIZON_YEARS,
) -> ForecastResult:
    from prophet import Prophet

    history = _to_yearly_series(df)
    prophet_df = history.rename(columns={"year": "ds", "suicide_rate": "y"})
    prophet_df["ds"] = pd.to_datetime(prophet_df["ds"], format="%Y")

    model = Prophet(yearly_seasonality=False, weekly_seasonality=False, daily_seasonality=False)
    model.fit(prophet_df)

    future = model.make_future_dataframe(periods=horizon, freq="YS")
    raw = model.predict(future)
    raw["year"] = raw["ds"].dt.year

    last_year = history["year"].max()
    forecast = raw[raw["year"] > last_year][["year", "yhat", "yhat_lower", "yhat_upper"]]
    forecast = forecast.rename(columns={
        "yhat": "predicted_rate",
        "yhat_lower": "lower",
        "yhat_upper": "upper",
    }).round(3).reset_index(drop=True)

    return ForecastResult(
        history=history,
        forecast=forecast,
        model_name="Prophet",
        trend=_trend_label(forecast["predicted_rate"].values),
    )


# ---------------------------------------------------------------------------
# ARIMA
# ---------------------------------------------------------------------------
def forecast_arima(
    df: pd.DataFrame,
    horizon: int = config.FORECAST_HORIZON_YEARS,
    order: tuple[int, int, int] = (1, 1, 1),
) -> ForecastResult:
    from statsmodels.tsa.arima.model import ARIMA

    history = _to_yearly_series(df)
    series = history.set_index("year")["suicide_rate"]

    model = ARIMA(series, order=order).fit()
    pred = model.get_forecast(steps=horizon)
    mean = pred.predicted_mean
    ci = pred.conf_int(alpha=0.2)

    last_year = int(series.index.max())
    future_years = list(range(last_year + 1, last_year + 1 + horizon))

    forecast = pd.DataFrame({
        "year": future_years,
        "predicted_rate": mean.values.round(3),
        "lower": ci.iloc[:, 0].values.round(3),
        "upper": ci.iloc[:, 1].values.round(3),
    })

    return ForecastResult(
        history=history,
        forecast=forecast,
        model_name="ARIMA",
        trend=_trend_label(forecast["predicted_rate"].values),
    )


# ---------------------------------------------------------------------------
# LSTM (GPU-friendly via TensorFlow)
# ---------------------------------------------------------------------------
def forecast_lstm(
    df: pd.DataFrame,
    horizon: int = config.FORECAST_HORIZON_YEARS,
    lookback: int = 4,
    epochs: int = 200,
) -> ForecastResult:
    import tensorflow as tf
    from tensorflow.keras.layers import LSTM, Dense
    from tensorflow.keras.models import Sequential

    tf.random.set_seed(config.RANDOM_SEED)
    np.random.seed(config.RANDOM_SEED)

    history = _to_yearly_series(df)
    series = history["suicide_rate"].values.astype("float32")

    if len(series) <= lookback + 1:
        # Fallback: not enough data for LSTM
        return forecast_arima(df, horizon=horizon)

    # Min-max normalize
    s_min, s_max = float(series.min()), float(series.max())
    span = max(s_max - s_min, 1e-6)
    norm = (series - s_min) / span

    X, y = [], []
    for i in range(len(norm) - lookback):
        X.append(norm[i:i + lookback])
        y.append(norm[i + lookback])
    X = np.array(X).reshape(-1, lookback, 1)
    y = np.array(y)

    model = Sequential([
        LSTM(32, input_shape=(lookback, 1)),
        Dense(1),
    ])
    model.compile(optimizer="adam", loss="mse")
    model.fit(X, y, epochs=epochs, verbose=0, batch_size=8)

    # Iterative forecast
    window = norm[-lookback:].tolist()
    preds = []
    for _ in range(horizon):
        inp = np.array(window[-lookback:]).reshape(1, lookback, 1)
        nxt = float(model.predict(inp, verbose=0)[0, 0])
        preds.append(nxt)
        window.append(nxt)

    preds = np.array(preds) * span + s_min
    # Approximate CI via residual std
    train_pred = model.predict(X, verbose=0).flatten() * span + s_min
    train_actual = y * span + s_min
    resid_std = float(np.std(train_actual - train_pred))

    last_year = int(history["year"].max())
    future_years = list(range(last_year + 1, last_year + 1 + horizon))

    forecast = pd.DataFrame({
        "year": future_years,
        "predicted_rate": preds.round(3),
        "lower": (preds - 1.28 * resid_std).round(3),
        "upper": (preds + 1.28 * resid_std).round(3),
    })

    return ForecastResult(
        history=history,
        forecast=forecast,
        model_name="LSTM",
        trend=_trend_label(forecast["predicted_rate"].values),
    )


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------
def forecast(
    df: pd.DataFrame,
    method: Literal["prophet", "arima", "lstm"] = "prophet",
    horizon: int = config.FORECAST_HORIZON_YEARS,
) -> ForecastResult:
    method = method.lower()
    if method == "prophet":
        return forecast_prophet(df, horizon=horizon)
    if method == "arima":
        return forecast_arima(df, horizon=horizon)
    if method == "lstm":
        return forecast_lstm(df, horizon=horizon)
    raise ValueError(f"Unknown forecasting method: {method}")
