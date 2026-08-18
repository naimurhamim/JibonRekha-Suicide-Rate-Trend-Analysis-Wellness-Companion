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
    "convertex": {
        "name": "Convertex (Light)",
        "primary": "#F7DB6A",        # Convertex Yellow/Gold
        "background": "#FFFFFF",     # Pure White
        "secondary_bg": "#FAFAFA",   # Very Light Gray (sidebar/cards)
        "text": "#2D3748",           # Dark text
        "accent": "#00BFFF",         # Bright Cyan/Blue for charts
        "muted": "#A0AEC0",          # Light grayish text
        "subtle": "#EDF2F7",         # Subtle borders
    }
}

# Plotly color sequence per theme
PLOTLY_PALETTE = {
    "convertex": ["#00BFFF", "#F7DB6A", "#2ECC71", "#9B59B6", "#E74C3C", "#34495E"],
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
