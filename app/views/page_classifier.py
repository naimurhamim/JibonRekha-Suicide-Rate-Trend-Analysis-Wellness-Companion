"""Risk classification page — predict risk level for a hypothetical scenario."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.charts import bar_chart
from app.theme import risk_pill
from src import config
from src.models.classifier import predict_risk, train_classifier


@st.cache_resource(show_spinner="Training risk classifier...")
def _train(df: pd.DataFrame):
    return train_classifier(df)


def render(df: pd.DataFrame) -> None:
    st.subheader("Risk Classifier")
    st.write(
        "Predicts risk level (Low / Medium / High) for a hypothetical demographic + "
        "socioeconomic scenario, using a Random Forest trained on historical data."
    )

    result = _train(df)

    c1, c2 = st.columns(2)
    c1.metric("Test accuracy", f"{result.accuracy * 100:.1f}%")
    c2.metric("Risk thresholds (per 100k)",
              f"{result.risk_thresholds[0]:.2f} / {result.risk_thresholds[1]:.2f}")

    with st.expander("Classification report"):
        st.code(result.report)

    st.markdown("#### Feature importance")
    st.plotly_chart(
        bar_chart(result.feature_importance, x="feature", y="importance",
                  title="Which features drive risk prediction"),
        use_container_width=True,
    )

    st.markdown("---")
    st.markdown("#### Predict risk for a scenario")

    with st.form("predict_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            year = st.number_input("Year", 2000, 2035, 2024, step=1)
            division = st.selectbox("Division", config.DIVISIONS)
            gender = st.selectbox("Gender", config.GENDERS)
        with col2:
            age_group = st.selectbox("Age group", config.AGE_GROUPS)
            population = st.number_input("Population", 100_000, 50_000_000, 5_000_000, step=100_000)
            gdp = st.number_input("GDP per capita (USD)", 300.0, 10_000.0, 2500.0, step=100.0)
        with col3:
            unemployment = st.number_input("Unemployment rate (%)", 0.0, 25.0, 4.5, step=0.1)
            literacy = st.number_input("Literacy rate (%)", 30.0, 100.0, 75.0, step=0.5)

        submitted = st.form_submit_button("Predict risk", type="primary")

    if submitted:
        sample = {
            "year": int(year),
            "division": division,
            "gender": gender,
            "age_group": age_group,
            "population": int(population),
            "gdp_per_capita": float(gdp),
            "unemployment_rate": float(unemployment),
            "literacy_rate": float(literacy),
        }
        prediction = predict_risk(result, sample)

        st.markdown(
            f"### Prediction: {risk_pill(prediction['risk_level'])}",
            unsafe_allow_html=True,
        )

        prob_df = pd.DataFrame(
            list(prediction["probabilities"].items()),
            columns=["risk_level", "probability"],
        )
        st.plotly_chart(
            bar_chart(prob_df, x="risk_level", y="probability", color="risk_level",
                      title="Class probabilities"),
            use_container_width=True,
        )
