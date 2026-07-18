"""Project-wide configuration for JibonRekha."""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = ROOT_DIR / "reports"
ASSETS_DIR = ROOT_DIR / "app" / "assets"

# Default dataset filename (Bangladesh-focused)
RAW_DATASET = "bangladesh_suicide_data.csv"
PROCESSED_DATASET = "bangladesh_suicide_clean.csv"

# ---------------------------------------------------------------------------
# Data schema
# ---------------------------------------------------------------------------
EXPECTED_COLUMNS = [
    "year",
    "division",
    "gender",
    "age_group",
    "suicide_count",
    "population",
    "gdp_per_capita",
    "unemployment_rate",
    "literacy_rate",
]

AGE_GROUPS = ["0-14", "15-24", "25-34", "35-54", "55-74", "75+"]
GENDERS = ["male", "female"]
DIVISIONS = [
    "Dhaka",
    "Chattogram",
    "Khulna",
    "Rajshahi",
    "Barishal",
    "Sylhet",
    "Rangpur",
    "Mymensingh",
]

# ---------------------------------------------------------------------------
# Modeling
# ---------------------------------------------------------------------------
RANDOM_SEED = 42
FORECAST_HORIZON_YEARS = 5
N_RISK_CLUSTERS = 3
RISK_LABELS = {0: "Low", 1: "Medium", 2: "High"}

# ---------------------------------------------------------------------------
# Theme
# ---------------------------------------------------------------------------
THEMES = {
    "sky": {
        "name": "Sky (Light)",
        "primary": "#3FA7E1",        # light blue
        "background": "#FFFFFF",     # white
        "secondary_bg": "#EAF4FB",   # very light blue tint
        "text": "#0D0D0D",           # near black
        "accent": "#1F6FA8",         # deeper blue
        "muted": "#5C7E96",          # readable mid-tone
        "subtle": "#D1E2EE",         # subtle borders / dividers
    },
    "aurum": {
        "name": "Aurum (Dark)",
        "primary": "#D4AF37",        # gold
        "background": "#121212",     # dark charcoal
        "secondary_bg": "#1E1E1E",   # slightly lighter dark
        "text": "#E8E8E8",           # light silver — primary body text
        "accent": "#F5D67A",         # bright gold accent
        "muted": "#9A9A9A",          # muted/caption — readable on dark
        "subtle": "#2A2A2A",         # subtle borders / dividers
    },
}

# Plotly color sequence per theme
PLOTLY_PALETTE = {
    "sky": ["#3FA7E1", "#1F6FA8", "#8FB8D6", "#0D0D0D", "#5BAEE0", "#A0D2EE"],
    "aurum": ["#D4AF37", "#F5D67A", "#C0C0C0", "#8B6F1A", "#E8C46B", "#A8A8A8"],
}


def ensure_directories() -> None:
    """Create all required project directories if they don't exist."""
    for path in (
        DATA_DIR,
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        MODELS_DIR,
        REPORTS_DIR,
        ASSETS_DIR,
    ):
        path.mkdir(parents=True, exist_ok=True)
