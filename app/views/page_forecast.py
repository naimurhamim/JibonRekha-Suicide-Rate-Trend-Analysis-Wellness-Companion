"""Forecasting page — Prophet / ARIMA / LSTM."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.charts import forecast_chart
from src.models.forecasting import forecast


def render(df: pd.DataFrame) -> None:
    st.subheader("Forecasting future suicide rate")

    c1, c2 = st.columns([1, 1])
    with c1:
        method = st.selectbox(
            "Model",
            ["prophet", "arima", "lstm"],
            format_func=lambda m: m.upper(),
        )
    with c2:
        horizon = st.slider("Forecast horizon (years)", 1, 10, 5)

    if st.button("Run forecast", type="primary"):
        with st.spinner(f"Training {method.upper()} model..."):
            try:
                result = forecast(df, method=method, horizon=horizon)
            except Exception as exc:
                st.error(f"Forecast failed: {exc}")
                return

        st.success(f"{result.model_name} forecast complete — trend: **{result.trend}**")

        st.plotly_chart(
            forecast_chart(result.history, result.forecast,
                           title=f"{result.model_name} — next {horizon} years"),
            use_container_width=True,
        )

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Historical data**")
            st.dataframe(result.history.tail(10), use_container_width=True)
        with c2:
            st.markdown("**Forecast**")
            st.dataframe(result.forecast, use_container_width=True)

        st.download_button(
            "Download forecast as CSV",
            result.forecast.to_csv(index=False).encode("utf-8"),
            file_name=f"forecast_{method}_{horizon}y.csv",
            mime="text/csv",
        )
    else:
        st.info("Pick a model and click **Run forecast** to see predictions.")
