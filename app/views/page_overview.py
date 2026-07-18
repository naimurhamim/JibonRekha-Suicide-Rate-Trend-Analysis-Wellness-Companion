"""Overview / KPI dashboard."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.charts import bar_chart, line_chart
from src.eda import summary_stats, top_divisions, yearly_trend


def render(df: pd.DataFrame) -> None:
    st.subheader("Overview")

    # Data provenance banner
    if "is_projected" in df.columns and df["is_projected"].any():
        real_max = int(df.loc[~df["is_projected"], "year"].max())
        proj_years = sorted(int(y) for y in df.loc[df["is_projected"], "year"].unique())
        st.info(
            "**Data source:** World Bank Open Data + WHO Global Health Observatory "
            f"(observed 2000–{real_max}). Subnational and age-group splits use "
            "documented incidence proportions from peer-reviewed Bangladesh studies "
            f"(Mashreky 2013, Khan 2017, Arafat 2021). "
            f"Years {proj_years[0]}–{proj_years[-1]} are linearly projected from the "
            "5-year trend pending the next WHO update."
        )

    stats = summary_stats(df)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Latest Year",
        stats["latest_year"],
        f"{stats['latest_rate']} per 100k",
    )
    c2.metric(
        "Overall Change",
        f"{stats['overall_change_pct']}%",
        f"since {stats['earliest_year']}",
    )
    c3.metric(
        "Peak Year",
        stats["peak_year"],
        f"{stats['peak_rate']} per 100k",
    )
    c4.metric(
        "Total Records",
        f"{stats['total_records']:,}",
    )

    st.markdown("### National yearly suicide rate")
    trend = yearly_trend(df)
    st.plotly_chart(
        line_chart(trend, x="year", y="suicide_rate", title="Suicide rate per 100,000 (Bangladesh)"),
        use_container_width=True,
    )

    st.markdown("### Top divisions by suicide rate (latest year)")
    latest_year = int(df["year"].max())
    top = top_divisions(df, year=latest_year, n=8)
    st.plotly_chart(
        bar_chart(top, x="division", y="suicide_rate", color="division",
                  title=f"Top divisions in {latest_year}"),
        use_container_width=True,
    )

    with st.expander("Show raw aggregated data"):
        st.dataframe(trend, use_container_width=True)
