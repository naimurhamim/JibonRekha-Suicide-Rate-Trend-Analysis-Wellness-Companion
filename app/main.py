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
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner="Fetching JibonRekha Health Data...")
def _load_data():
    return load_processed_data()


def main() -> None:
    inject_css()

    # ---- Sidebar ----
    with st.sidebar:
        st.markdown("### JibonRekha")
        st.caption("জীবনরেখা — Lifeline")

        # Language toggle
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

        st.divider()

        # Navigation using streamlit_option_menu
        from streamlit_option_menu import option_menu
        
        nav_options = [
            ("overview", t("nav.overview"), "house"),
            ("trends", t("nav.trends"), "graph-up"),
            ("forecast", t("nav.forecast"), "clock-history"),
            ("clustering", t("nav.clustering"), "diagram-3"),
            ("classifier", t("nav.classifier"), "shield-check"),
            ("wellness", t("nav.wellness"), "heart-pulse"),
        ]
        
        nav_keys = [opt[0] for opt in nav_options]
        nav_labels = [opt[1] for opt in nav_options]
        nav_icons = [opt[2] for opt in nav_options]

        # Use option_menu for highlighted selection
        choice_label = option_menu(
            menu_title=None,
            options=nav_labels,
            icons=nav_icons,
            menu_icon="cast",
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "transparent"},
                "icon": {"color": "#A0AEC0", "font-size": "16px"}, 
                "nav-link": {"font-size": "14px", "text-align": "left", "margin":"0px", "color": "#718096", "--hover-color": "#EDF2F7", "border-radius": "8px"},
                "nav-link-selected": {"background-color": "#FEF9E7", "color": "#B7791F", "font-weight": "bold", "border-left": "4px solid #F4D03F", "border-radius": "0 8px 8px 0"},
            }
        )
        page = nav_keys[nav_labels.index(choice_label)]

        st.divider()
        
        # Load data early to show Quick Stats in sidebar
        df = _load_data()
        
        # Quick Stats Widget
        st.markdown(f"**Quick Stats ({df['year'].max()})**")
        latest_year = df["year"].max()
        latest_data = df[df["year"] == latest_year]
        total_suicides = latest_data["suicide_count"].sum()
        total_pop = latest_data["population"].sum()
        national_rate = (total_suicides / total_pop) * 100_000
        
        st.info(f"**National Rate:** {national_rate:.2f} per 100k")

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
        subtitle="AI-driven suicide rate trend analysis and wellness companion for Bangladesh",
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
