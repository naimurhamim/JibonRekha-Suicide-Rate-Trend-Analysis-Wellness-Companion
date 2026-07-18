"""JibonRekha — Streamlit dashboard entry point."""
from __future__ import annotations

import sys
from pathlib import Path

# Make project root importable when running `streamlit run app/main.py`
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from app.theme import get_active_theme, inject_css, render_hero, toggle_theme
from app.views import (
    page_classifier,
    page_clustering,
    page_forecast,
    page_overview,
    page_trends,
    page_wellness,
)
from src.data_loader import load_processed_data
from src.wellness.i18n import get_locale, set_locale, t


# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="JibonRekha — Suicide Trend Analysis",
    page_icon="🪷",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner="Loading dataset...")
def _load_data():
    return load_processed_data()


def main() -> None:
    inject_css()

    # ---- Sidebar ----
    with st.sidebar:
        st.markdown("### 🪷 JibonRekha")
        st.caption("জীবনরেখা — Lifeline")

        # Language toggle (applies app-wide via shared session state)
        current_locale = get_locale()
        new_locale = st.radio(
            t("sidebar.language"),
            options=["en", "bn"],
            format_func=lambda code: "EN" if code == "en" else "বাং",
            index=0 if current_locale == "en" else 1,
            horizontal=True,
            key="app_locale_toggle",
        )
        if new_locale != current_locale:
            set_locale(new_locale)  # type: ignore[arg-type]
            st.rerun()

        active = get_active_theme()
        theme_label = "🌙 Switch to Aurum (Dark)" if active == "sky" else "☀️ Switch to Sky (Light)"
        if st.button(theme_label, use_container_width=True):
            toggle_theme()
            st.rerun()

        st.divider()

        # Locale-aware navigation labels
        nav_options = [
            ("overview", t("nav.overview")),
            ("trends", t("nav.trends")),
            ("forecast", t("nav.forecast")),
            ("clustering", t("nav.clustering")),
            ("classifier", t("nav.classifier")),
            ("wellness", t("nav.wellness")),
        ]
        nav_keys = [k for k, _ in nav_options]
        nav_labels = [lab for _, lab in nav_options]
        choice_label = st.radio(
            "Navigate",
            options=nav_labels,
            label_visibility="collapsed",
        )
        page = nav_keys[nav_labels.index(choice_label)]

        st.divider()

        st.caption(
            "**Disclaimer:** Educational/research project. "
            "Not a clinical tool. If you or someone you know is in crisis, "
            "please contact **MD Naimur Rashid: +880 1860 594639**."
        )

        st.markdown(
            f"""
            <div class="jr-credit">
                <span class="jr-credit-line">{t('credit.built_by')}</span><br>
                <span class="jr-credit-contact">{t('credit.contact')}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ---- Hero ----
    render_hero(
        title="JibonRekha",
        subtitle="AI-driven suicide rate trend analysis for Bangladesh",
    )

    # ---- Data ----
    df = _load_data()

    # ---- Routing ----
    if page == "overview":
        page_overview.render(df)
    elif page == "trends":
        page_trends.render(df)
    elif page == "forecast":
        page_forecast.render(df)
    elif page == "clustering":
        page_clustering.render(df)
    elif page == "classifier":
        page_classifier.render(df)
    elif page == "wellness":
        page_wellness.render()


if __name__ == "__main__":
    main()
