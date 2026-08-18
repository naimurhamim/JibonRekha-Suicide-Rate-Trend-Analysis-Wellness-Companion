"""Trend analysis page — gender, age, division breakdowns."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.charts import bar_chart, heatmap, line_chart
from src.eda import (
    age_breakdown,
    division_breakdown,
    gender_breakdown,
    yoy_growth,
)


def render(df: pd.DataFrame) -> None:
    st.subheader("Trend Analysis")

    min_y, max_y = int(df["year"].min()), int(df["year"].max())
    year_range = st.slider("Year range", min_y, max_y, (min_y, max_y))
    f = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]

    tab1, tab2, tab3, tab4 = st.tabs(["Gender", "Age groups", "Divisions", "YoY change"])

    with tab1:
        g = gender_breakdown(f)
        st.plotly_chart(
            line_chart(g, x="year", y="suicide_rate", color="gender",
                       title="Suicide rate by gender", show_events=True),
            use_container_width=True,
        )

    with tab2:
        a = age_breakdown(f)
        st.plotly_chart(
            line_chart(a, x="year", y="suicide_rate", color="age_group",
                       title="Suicide rate by age group", show_events=True),
            use_container_width=True,
        )
        st.plotly_chart(
            heatmap(a, x="year", y="age_group", z="suicide_rate",
                    title="Heatmap: age group × year"),
            use_container_width=True,
        )

    with tab3:
        d = division_breakdown(f)
        st.plotly_chart(
            line_chart(d, x="year", y="suicide_rate", color="division",
                       title="Suicide rate by division", show_events=True),
            use_container_width=True,
        )
        latest = d[d["year"] == d["year"].max()].sort_values("suicide_rate", ascending=False)
        st.plotly_chart(
            bar_chart(latest, x="division", y="suicide_rate", color="division",
                      title=f"Division comparison — {int(latest['year'].iloc[0])}"),
            use_container_width=True,
        )

    with tab4:
        yoy = yoy_growth(f)
        st.plotly_chart(
            bar_chart(yoy.dropna(), x="year", y="yoy_change",
                      title="Year-over-year change in national suicide rate (%)"),
            use_container_width=True,
        )
        st.dataframe(yoy, use_container_width=True)
