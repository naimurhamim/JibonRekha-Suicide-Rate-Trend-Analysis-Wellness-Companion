"""Risk clustering page — group divisions into risk tiers."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.charts import bar_chart
from app.theme import risk_pill
from src.models.clustering import cluster_divisions


def render(df: pd.DataFrame) -> None:
    st.subheader("Risk Clustering of Divisions")
    st.write(
        "K-Means groups divisions into Low / Medium / High risk tiers based on average "
        "suicide rate, unemployment, GDP, and literacy."
    )

    if st.button("Run clustering", type="primary"):
        with st.spinner("Clustering..."):
            result = cluster_divisions(df)

        st.success("Clustering complete.")

        # Pills view
        st.markdown("#### Risk assignment")
        for _, row in result.assignments.iterrows():
            colA, colB = st.columns([1, 4])
            with colA:
                st.markdown(risk_pill(row["risk_level"]), unsafe_allow_html=True)
            with colB:
                st.markdown(
                    f"**{row['division']}** — avg rate: {row['avg_rate']:.2f} per 100k"
                )

        st.markdown("#### Detailed feature table")
        st.dataframe(result.assignments, use_container_width=True)

        st.plotly_chart(
            bar_chart(result.assignments, x="division", y="avg_rate", color="risk_level",
                      title="Average suicide rate by division (colored by risk tier)"),
            use_container_width=True,
        )

        st.markdown("#### Cluster centroids")
        st.dataframe(result.centroids, use_container_width=True)
    else:
        st.info("Click **Run clustering** to compute risk tiers.")
