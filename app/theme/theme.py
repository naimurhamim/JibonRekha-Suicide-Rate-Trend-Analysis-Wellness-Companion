"""Theme management for JibonRekha dashboard.

Two themes:
  - Sky (Light): Light Blue + White + Black
  - Aurum (Dark): Gold + Dark + Silver
"""
from __future__ import annotations

import streamlit as st

from src import config


def get_active_theme() -> str:
    """Return the active theme name from session state."""
    if "theme" not in st.session_state:
        st.session_state.theme = "sky"
    return st.session_state.theme


def get_theme_colors() -> dict:
    return config.THEMES[get_active_theme()]


def get_palette() -> list[str]:
    return config.PLOTLY_PALETTE[get_active_theme()]


def toggle_theme() -> None:
    st.session_state.theme = "aurum" if get_active_theme() == "sky" else "sky"


def inject_css() -> None:
    """Inject theme-aware CSS into the Streamlit app."""
    t = get_theme_colors()
    is_dark = get_active_theme() == "aurum"
    # Dark/light sensitive helpers
    crisis_bg = "linear-gradient(135deg, #4A1818 0%, #5C1F1F 100%)" if is_dark else "linear-gradient(135deg, #FFE5E5 0%, #FFCFCF 100%)"
    crisis_text = "#FFD0D0" if is_dark else "#6E1A1A"
    crisis_border = "#E04A4A"
    badge_shadow = "rgba(0,0,0,0.4)" if is_dark else "rgba(0,0,0,0.08)"
    code_bg = "#181818" if is_dark else "#F4F8FB"
    # State-badge backgrounds tuned per theme so legibility stays high
    if is_dark:
        bg_thriving, fg_thriving = "#1F4A33", "#9DE6BC"
        bg_strain, fg_strain     = "#5A3B14", "#FFD49A"
        bg_needs, fg_needs       = "#5C1F1F", "#FFB3B3"
    else:
        bg_thriving, fg_thriving = "#D6F2E2", "#1B6B3F"
        bg_strain, fg_strain     = "#FFE9CB", "#8A4B00"
        bg_needs, fg_needs       = "#FFD9D9", "#8B1F1F"

    css = f"""
    <style>
        /* ================ Root ================ */
        .stApp {{
            background: {t['background']};
            color: {t['text']};
        }}
        .stApp, .stApp p, .stApp span, .stApp li, .stApp label,
        .stApp div, .stApp [data-testid="stMarkdownContainer"] p {{
            color: {t['text']};
        }}

        /* ================ Sidebar ================ */
        section[data-testid="stSidebar"] {{
            background: {t['secondary_bg']};
            border-right: 1px solid {t['subtle']};
        }}
        section[data-testid="stSidebar"] * {{
            color: {t['text']} !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        section[data-testid="stSidebar"] small,
        section[data-testid="stSidebar"] .stCaption {{
            color: {t['muted']} !important;
        }}

        /* ================ Headings ================ */
        h1, h2, h3, h4, h5, h6 {{
            color: {t['accent']} !important;
            font-weight: 700;
        }}

        /* ================ Captions / small text ================ */
        [data-testid="stCaptionContainer"], .stCaption, small {{
            color: {t['muted']} !important;
        }}

        /* ================ Metric cards ================ */
        [data-testid="stMetric"] {{
            background: {t['secondary_bg']};
            border: 1px solid {t['subtle']};
            border-radius: 12px;
            padding: 14px 18px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.25);
        }}
        [data-testid="stMetricLabel"] p {{
            color: {t['muted']} !important;
            font-weight: 500;
        }}
        [data-testid="stMetricValue"] {{
            color: {t['accent']} !important;
        }}
        [data-testid="stMetricDelta"] {{
            color: {t['text']} !important;
        }}

        /* ================ Buttons ================ */
        .stButton > button {{
            background: {t['primary']};
            color: {t['background']};
            border: none;
            border-radius: 8px;
            padding: 8px 18px;
            font-weight: 600;
            transition: transform 0.1s ease, box-shadow 0.2s ease;
        }}
        .stButton > button:hover:not(:disabled) {{
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.25);
            background: {t['accent']};
            color: {t['background']};
        }}
        .stButton > button:disabled {{
            opacity: 0.55;
            cursor: not-allowed;
        }}
        .stDownloadButton > button {{
            background: {t['secondary_bg']};
            color: {t['accent']};
            border: 1px solid {t['primary']};
        }}
        .stDownloadButton > button:hover {{
            background: {t['primary']};
            color: {t['background']};
        }}

        /* ================ Inputs / selects / radios ================ */
        .stSelectbox div[data-baseweb="select"],
        .stMultiSelect div[data-baseweb="select"],
        .stTextInput input, .stNumberInput input, .stTextArea textarea {{
            background: {t['secondary_bg']} !important;
            color: {t['text']} !important;
            border-radius: 8px;
        }}
        .stRadio > div, .stCheckbox > div {{
            color: {t['text']} !important;
        }}
        /* Radio option labels */
        .stRadio label, .stRadio label p {{
            color: {t['text']} !important;
        }}

        /* ================ Slider ================ */
        .stSlider [data-baseweb="slider"] [role="slider"] {{
            background: {t['primary']};
        }}

        /* ================ Tabs ================ */
        .stTabs [data-baseweb="tab-list"] {{
            border-bottom: 1px solid {t['subtle']};
        }}
        .stTabs [data-baseweb="tab"] {{
            color: {t['muted']};
        }}
        .stTabs [aria-selected="true"] {{
            color: {t['accent']} !important;
            border-bottom-color: {t['accent']} !important;
        }}

        /* ================ Tables ================ */
        .stDataFrame {{
            border-radius: 10px;
            overflow: hidden;
        }}

        /* ================ Alerts (info / warning / success / error) ================ */
        [data-testid="stAlert"] {{
            background: {t['secondary_bg']} !important;
            color: {t['text']} !important;
            border: 1px solid {t['subtle']};
            border-radius: 10px;
        }}
        [data-testid="stAlert"] p, [data-testid="stAlert"] svg {{
            color: {t['text']} !important;
            fill: {t['text']} !important;
        }}

        /* ================ Code blocks ================ */
        pre, code {{
            background: {code_bg} !important;
            color: {t['text']} !important;
            border-radius: 6px;
        }}

        /* ================ Dividers ================ */
        hr {{
            border-color: {t['subtle']} !important;
            opacity: 0.6;
        }}

        /* ================ Progress bar ================ */
        [data-testid="stProgress"] > div > div > div > div {{
            background: {t['primary']} !important;
        }}

        /* ================ Plotly chart background sync ================ */
        .stPlotlyChart, .js-plotly-plot {{
            background: transparent !important;
        }}

        /* ================ Hero banner ================ */
        .jr-hero {{
            background: linear-gradient(135deg, {t['primary']} 0%, {t['accent']} 100%);
            color: {t['background']};
            padding: 22px 28px;
            border-radius: 14px;
            margin-bottom: 22px;
            box-shadow: 0 6px 24px rgba(0,0,0,0.35);
        }}
        .jr-hero h1 {{
            color: {t['background']} !important;
            margin: 0;
            font-size: 1.9rem;
        }}
        .jr-hero p {{
            color: {t['background']} !important;
            margin: 6px 0 0 0;
            opacity: 0.92;
        }}

        /* ================ Risk pill ================ */
        .jr-pill {{
            display: inline-block;
            padding: 4px 14px;
            border-radius: 999px;
            font-weight: 600;
            font-size: 0.85rem;
        }}
        .jr-pill-low    {{ background: {bg_thriving}; color: {fg_thriving}; }}
        .jr-pill-medium {{ background: {bg_strain};   color: {fg_strain}; }}
        .jr-pill-high   {{ background: {bg_needs};    color: {fg_needs}; }}

        /* ================ Wellness state badge ================ */
        .jr-state-badge {{
            display: inline-block;
            padding: 6px 18px;
            border-radius: 999px;
            font-weight: 700;
            font-size: 1rem;
            letter-spacing: 0.2px;
            box-shadow: 0 2px 8px {badge_shadow};
        }}
        .jr-state-thriving {{ background: {bg_thriving}; color: {fg_thriving} !important; }}
        .jr-state-coping   {{ background: {t['secondary_bg']}; color: {t['accent']} !important; border: 1px solid {t['primary']}; }}
        .jr-state-strain   {{ background: {bg_strain}; color: {fg_strain} !important; }}
        .jr-state-needs    {{ background: {bg_needs};  color: {fg_needs} !important; }}

        /* ================ Wellness card ================ */
        .jr-wellness-card {{
            background: {t['secondary_bg']};
            border: 1px solid {t['subtle']};
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 14px;
            color: {t['text']};
        }}
        .jr-wellness-card strong {{
            color: {t['accent']};
        }}
        .jr-helpline-footer {{
            border-left: 4px solid {crisis_border};
        }}

        /* ================ Crisis card ================ */
        .jr-crisis-card {{
            background: {crisis_bg};
            color: {crisis_text} !important;
            border: 2px solid {crisis_border};
            border-radius: 14px;
            padding: 18px 22px;
            margin: 16px 0;
            box-shadow: 0 4px 20px rgba(224,74,74,0.25);
        }}
        .jr-crisis-card h4, .jr-crisis-card p, .jr-crisis-card strong, .jr-crisis-card a {{
            color: {crisis_text} !important;
            margin: 0 0 8px 0;
        }}

        /* ================ Per-question card ================ */
        .jr-question-card {{
            background: {t['secondary_bg']};
            border: 1px solid {t['subtle']};
            border-radius: 14px;
            padding: 22px 24px;
            margin: 12px 0;
        }}
        .jr-question-card .jr-q-label {{
            color: {t['muted']};
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 6px;
        }}
        .jr-question-card .jr-q-text {{
            color: {t['text']};
            font-size: 1.05rem;
            line-height: 1.55;
            margin: 0;
        }}

        /* ================ Sidebar credit block ================ */
        .jr-credit {{
            margin-top: 14px;
            padding: 10px 12px;
            border-top: 1px solid {t['subtle']};
            font-size: 0.78rem;
            line-height: 1.5;
            color: {t['muted']};
        }}
        .jr-credit-line {{
            color: {t['accent']};
            font-weight: 600;
        }}
        .jr-credit-contact {{
            color: {t['muted']};
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_hero(title: str, subtitle: str = "") -> None:
    st.markdown(
        f"""
        <div class="jr-hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def risk_pill(risk: str) -> str:
    cls = f"jr-pill jr-pill-{risk.lower()}"
    return f'<span class="{cls}">{risk} Risk</span>'


# ---------------------------------------------------------------------------
# Wellness state badge
# ---------------------------------------------------------------------------
_STATE_CSS_CLASS: dict[str, str] = {
    "Thriving": "jr-state-thriving",
    "Coping Well": "jr-state-coping",
    "Feeling the Strain": "jr-state-strain",
    "Needs Support": "jr-state-needs",
}


def state_badge(state: str, label: str | None = None) -> str:
    """Return HTML span for a wellness state badge.

    `state` is the canonical English state name (used for CSS class).
    `label` is the localized display label (defaults to state).
    """
    cls = _STATE_CSS_CLASS.get(state, "jr-state-coping")
    text = label or state
    return f'<span class="jr-state-badge {cls}">{text}</span>'
