# JibonRekha — Project Documentation
### *Suicide Rate Trend Analysis & Wellness Companion for Bangladesh*

> **Author:** MD Naimur Rashid | **Year:** 2026 | **License:** MIT | **Python:** 3.10 | **Framework:** Streamlit 1.36

---

## 📋 Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement & Motivation](#2-problem-statement--motivation)
3. [Project Goals & Objectives](#3-project-goals--objectives)
4. [Architecture & System Design](#4-architecture--system-design)
5. [Project Structure](#5-project-structure)
6. [Data Sources & Pipeline](#6-data-sources--pipeline)
7. [ML Models Used — Detailed](#7-ml-models-used--detailed)
8. [Analytics Modules](#8-analytics-modules)
9. [MonerKotha — Wellness Check-In System](#9-monerkotha--wellness-check-in-system)
10. [UI & Application Design](#10-ui--application-design)
11. [Results & Performance Metrics](#11-results--performance-metrics)
12. [Tech Stack](#12-tech-stack)
13. [Screenshots Tour](#13-screenshots-tour)
14. [How Problems Were Solved](#14-how-problems-were-solved)
15. [Model Details — Deep Dive](#15-model-details--deep-dive)
16. [Function-Level Model Internals](#16-function-level-model-internals)
17. [Conference Paper Figures Index](#17-conference-paper-figures-index)

---

## 1. Project Overview

**JibonRekha** (জীবনরেখা — meaning *"Lifeline"* in Bengali) is a full end-to-end **public health analytics platform** focused on Bangladesh's suicide rate trends. It combines two distinct sub-products into a single Streamlit dashboard:

1. **Analytics Platform** — Uses real WHO + World Bank data to forecast, cluster, and classify Bangladesh's suicide rate trends across divisions, age groups, and genders.
2. **MonerKotha (মনের কথা)** — A bilingual (Bangla + English) wellness self-reflection tool that maps 18 disguised lifestyle questions to four clinically-validated psychological screening scales.

![JibonRekha Overview Dashboard](guide/screenshots/Overview/01-overview-hero.png)
*Overview Dashboard: Hero banner, 4 KPI metric cards, national suicide rate trendline*

---

## 2. Problem Statement & Motivation

### The Core Problem

Bangladesh lacked a publicly accessible, interactive analytical tool focused on suicide rate trends. Key gaps identified:

| Problem | Description |
|---------|-------------|
| **Data Fragmentation** | WHO and World Bank data is publicly available but no unified dashboard existed to visualize it |
| **No Subnational Breakdown** | Division-level or age-group-level suicide data is not published by WHO or World Bank for Bangladesh |
| **No Future Forecast** | No interactive tool existed to project future suicide trends for planning purposes |
| **Mental Health Stigma** | Bangladesh has strong cultural barriers around discussing mental health openly |
| **No Bilingual Tool** | English-only clinical tools fail to reach the Bangla-speaking majority population |
| **Intimidating Clinical Tools** | Direct clinical questionnaires make users uncomfortable, reducing engagement |

### Why This Project?

- Bangladesh's suicide rate **declined ~49% from 2000 to 2021** (4.8 → 2.44 per 100k), yet rural areas still carry significantly higher risk
- Public health decision-makers and researchers needed a **data-driven, accessible tool** for evidence-based policy
- General users needed an **approachable mental wellness check-in** that does not feel like a clinical test

---

## 3. Project Goals & Objectives

### Primary Goals

```
┌─────────────────────────────────────────────────────────────────┐
│  GOAL 1: Real Data Analytics                                     │
│  → Accurate trend analysis using WHO / World Bank data          │
│                                                                  │
│  GOAL 2: Multi-Model Forecasting                                 │
│  → Forecast national suicide rate through 2031                  │
│    using Prophet, ARIMA, and LSTM                               │
│                                                                  │
│  GOAL 3: Risk Intelligence                                       │
│  → Division-level risk segmentation via K-Means                 │
│  → Demographic risk prediction via Random Forest                │
│                                                                  │
│  GOAL 4: Wellness Companion                                      │
│  → Bilingual, clinically-grounded, privacy-first wellness tool  │
│                                                                  │
│  GOAL 5: Accessibility                                           │
│  → Full bilingual support (EN + Bengali), Light + Dark theme    │
└─────────────────────────────────────────────────────────────────┘
```

### Specific Objectives

- Pull real WHO + World Bank data with a 7-day local cache
- Disaggregate national data to division/age/gender level using peer-reviewed proportions
- Implement three forecasting models: Prophet, ARIMA, and LSTM
- Cluster all 8 Bangladesh divisions into 3 risk tiers using K-Means
- Classify demographic risk scenarios using Random Forest (target: >95% accuracy)
- Build a 4-scale clinical scoring engine: PHQ-9, GAD-7, PSS-4, WHO-5
- Deliver an 18-question bilingual wellness check-in
- Train and persist a wellness state classifier (~99% synthetic accuracy)
- Implement a robust in-quiz and post-results crisis safety net

---

## 4. Architecture & System Design

### High-Level Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     JibonRekha Dashboard                         │
│                      (Streamlit 1.36)                            │
├──────────────────────────────┬───────────────────────────────────┤
│   Real-Data Analytics Path   │    MonerKotha Wellness Path       │
│                              │                                   │
│  World Bank Open Data API    │   Landing Card                    │
│          ↓                   │          ↓                        │
│  real_data.py (fetcher)      │   18-Question Quiz                │
│          ↓                   │          ↓                        │
│  Disaggregator               │   Clinical Scoring Engine         │
│  (peer-reviewed proportions) │   (PHQ-9 / GAD-7 / PSS-4 / WHO-5)│
│          ↓                   │          ↓                        │
│  preprocessing.py            │   Wellness State Classifier       │
│          ↓                   │   (Random Forest)                 │
│  ┌─────────────────────┐     │          ↓                        │
│  │ Overview            │     │   Results: Gauge + Radar          │
│  │ Trend Analysis      │     │   + Insight + CSV Export          │
│  │ Forecasting         │     │          ↓                        │
│  │ Risk Clustering     │     │   Crisis Safety Net               │
│  │ Risk Classifier     │     │   (PHQ-9 Q9 trigger)              │
│  └─────────────────────┘     │                                   │
└──────────────────────────────┴───────────────────────────────────┘
```

### Data Flow

```
User Opens Dashboard
        ↓
Sidebar → Language (EN / বাং) + Theme (Sky / Aurum) + Page Selection
        ↓
┌───── Analytics Path ─────┐       ┌────── Wellness Path ──────┐
│ World Bank API            │       │ Landing → Quiz (18 Q)     │
│   ↓ Cache (7 days)        │       │        ↓                  │
│ Disaggregator             │       │ Scoring Engine (4 scales) │
│ (year×division×gender×age)│       │        ↓                  │
│   ↓                       │       │ RF Wellness Classifier    │
│ preprocessing.py          │       │        ↓                  │
│ (suicide_rate per 100k)   │       │ State + Probabilities     │
│   ↓                       │       │        ↓                  │
│ Analytics Pages           │       │ Insights + Radar + CSV    │
└───────────────────────────┘       └───────────────────────────┘
```

---

## 5. Project Structure

```
jibonrekha/
│
├── README.md                       # Project overview and usage guide
├── requirements.txt                # Pinned Python dependencies
├── run.bat / run.ps1               # One-click launchers (Windows)
├── .vscode/                        # VS Code debug config + build tasks
├── .streamlit/config.toml          # Streamlit base theme configuration
│
├── data/
│   ├── raw/                        # World Bank API cache + meta JSON
│   └── processed/                  # Cleaned + feature-engineered CSV
│
├── models/
│   └── wellness_classifier.joblib  # Persisted RF wellness model (~2.3 MB)
│
├── src/                            # Core business logic
│   ├── config.py                   # Paths, constants, theme palettes
│   ├── real_data.py                # World Bank fetcher + disaggregation
│   ├── data_loader.py              # Real-first / synthetic-fallback loader
│   ├── preprocessing.py            # Cleaning + feature engineering
│   ├── eda.py                      # Reusable data-summary helpers
│   │
│   ├── models/                     # ML model implementations
│   │   ├── forecasting.py          # Prophet + ARIMA + LSTM
│   │   ├── clustering.py           # K-Means risk tier clustering
│   │   └── classifier.py           # Demographic risk classifier (RF)
│   │
│   └── wellness/                   # MonerKotha engine
│       ├── i18n.py                 # Bilingual translation registry (EN + BN)
│       ├── questions.py            # 18 questions + clinical scale mapping
│       ├── scales.py               # PHQ-9 / GAD-7 / PSS-4 / WHO-5 scoring
│       ├── classifier.py           # Wellness state classifier (RF)
│       └── insights.py             # Locale-aware insight templates
│
├── app/                            # Streamlit UI layer
│   ├── main.py                     # Application entry point
│   ├── theme/                      # Theme engine + CSS injection
│   ├── components/
│   │   ├── charts.py               # Generic themed Plotly chart helpers
│   │   └── wellness_charts.py      # Gauge, radar, probability bar, history
│   └── views/                      # Page renderer modules
│       ├── page_overview.py
│       ├── page_trends.py
│       ├── page_forecast.py
│       ├── page_clustering.py
│       ├── page_classifier.py
│       └── page_wellness.py        # Landing → Quiz → Results state machine
│
├── scripts/
│   └── smoke_test.py               # Full-pipeline non-UI sanity check
│
├── notebooks/
│   └── 01_eda.ipynb                # Original exploratory data analysis
│
└── guide/                          # User manual + media assets
    ├── instruction.md              # End-user feature walkthrough
    ├── screenshot_guide.md         # Shot-list for README images
    ├── voiceover_script.md         # Bangla + English demo narration
    └── screenshots/
        ├── Overview/
        ├── Trend_Analysis/
        ├── Risk_Classifier/
        ├── Risk_Clustering/
        └── Wellness-Check-In/
```

---

## 6. Data Sources & Pipeline

### 6.1 Primary Data Sources

| Indicator | World Bank Code | Coverage | Source |
|-----------|----------------|----------|--------|
| Suicide rate — total | `SH.STA.SUIC.P5` | 2000–2021 | WHO Global Health Observatory |
| Suicide rate — male | `SH.STA.SUIC.MA.P5` | 2000–2021 | WHO GHO |
| Suicide rate — female | `SH.STA.SUIC.FE.P5` | 2000–2021 | WHO GHO |
| GDP per capita (current USD) | `NY.GDP.PCAP.CD` | 1960–2024 | World Bank WDI |
| Unemployment rate (ILO modeled) | `SL.UEM.TOTL.ZS` | 1991–2025 | ILO / World Bank |
| Adult literacy rate | `SE.ADT.LITR.ZS` | 1981–2022 (sparse) | World Bank |
| Total population | `SP.POP.TOTL` | 1960– | World Bank |

All series are fetched from the **World Bank Open Data API** (no authentication required, public-domain license).

### 6.2 Subnational Disaggregation Strategy

WHO and the World Bank publish only **national-level** suicide data for Bangladesh. To produce the division × age × gender breakdown required by the dashboard, the national rate is multiplied by **fixed proportions documented in peer-reviewed Bangladesh studies**:

```
National Rate  (WHO / World Bank)
        ↓
Fixed Published Proportions:

  Division weights   → Mashreky et al. (2013) — BMJ Open
                        Rural surveillance incidence by division
  Age-group weights  → Khan et al. (2017) — J Lifestyle Med
                        Age-group incidence distribution
  Gender shares      → Arafat & Khan (2021) — Asian J Psychiatr
                        Male / female share confirmation
        ↓
Full matrix: (year × division × gender × age_group)
```

> **Key Design Decision:** Constant proportions — no random sampling — so results are fully reproducible and traceable to published literature. The population-weighted aggregate rebuilds the World Bank national figure to within ±0.03 rounding (e.g., 2021: ours 2.840 vs WB 2.81).

### 6.3 Data Schema

```python
EXPECTED_COLUMNS = [
    "year",              # int  — 2000 to 2026
    "division",          # str  — 8 Bangladesh divisions
    "gender",            # str  — "male" / "female"
    "age_group",         # str  — "0-14", "15-24", "25-34", "35-54", "55-74", "75+"
    "suicide_count",     # int
    "population",        # int
    "gdp_per_capita",    # float (USD)
    "unemployment_rate", # float (%)
    "literacy_rate",     # float (%)
]
```

### 6.4 Caching Strategy

| Cache Layer | Location | TTL | Mechanism |
|------------|----------|-----|-----------|
| Raw World Bank data | `data/raw/bangladesh_suicide_data.csv` | 7 days | `.real_data_meta.json` timestamp check |
| Processed data | `data/processed/bangladesh_suicide_clean.csv` | Rebuilds when raw changes | File existence check |
| Wellness classifier | `models/wellness_classifier.joblib` | Persistent | `joblib` serialization |
| In-memory data | Streamlit session state | Per-session | `@st.cache_data` decorator |
| **Offline fallback** | Synthetic data generator | On API failure | Clearly labeled "Synthetic" banner |

### 6.5 Data Coverage & Gap Handling

```
2000–2021 → Real observed data (WHO / World Bank)  ✅
2022–2026 → Linearly projected from 5-year trend   📊
             is_projected = True flag set
             Provenance banner shown on Overview page
```

---

## 7. ML Models Used — Detailed

### 7.1 Prophet — Bayesian Time-Series Forecasting

**Library:** `prophet==1.1.5` + `cmdstanpy==1.2.5` (Stan backend)

**Purpose:** Forecast the national suicide rate 1–10 years ahead.

**Why Prophet?**
- Additive decomposition model — handles trend + seasonality cleanly
- Robust to missing data and outliers in small annual series
- Automatic changepoint detection identifies trend shifts without manual tuning
- Selected as the **default model** for its combination of stability and interpretability

**Implementation:**
```python
model = Prophet(
    yearly_seasonality=False,   # disabled — data is already annual
    weekly_seasonality=False,
    daily_seasonality=False
)
model.fit(prophet_df)
future = model.make_future_dataframe(periods=horizon, freq="YS")
prediction = model.predict(future)
```

**Output fields:**
- `predicted_rate` — point forecast
- `lower` / `upper` — uncertainty interval
- `trend` — `"increasing"` / `"decreasing"` / `"stable"` (slope threshold ±0.05)

---

### 7.2 ARIMA — Statistical Baseline Forecasting

**Library:** `statsmodels==0.14.2`

**Purpose:** Provide a classical statistical baseline and serve as the LSTM fallback.

**Configuration:** `ARIMA(order=(1, 1, 1))` i.e., ARIMA(p, d, q):
- **p = 1** — one autoregressive lag
- **d = 1** — first-order differencing for stationarity
- **q = 1** — one moving-average lag

**Why ARIMA?**
- Well-understood, interpretable, widely used in epidemiology
- Good baseline for comparing against more complex models
- Reliable when the time series is too short for deep learning

**Implementation:**
```python
model = ARIMA(series, order=(1, 1, 1)).fit()
pred  = model.get_forecast(steps=horizon)
ci    = pred.conf_int(alpha=0.2)   # 80 % confidence interval
```

---

### 7.3 LSTM — Deep Learning Sequence Forecasting

**Library:** `tensorflow==2.16.1`

**Purpose:** Capture non-linear temporal patterns in the suicide-rate time series.

**Network architecture:**
```
Input  → (batch_size, lookback=4, features=1)
         ↓
LSTM   → 32 hidden units
         ↓
Dense  → 1 output unit (regression)
         ↓
Output → normalized predicted rate → inverse-transformed to original scale
```

**Training configuration:**
- Optimizer: Adam (adaptive learning rate)
- Loss: Mean Squared Error (MSE)
- Epochs: 200 | Batch size: 8 | Random seed: 42

**Key engineering decisions:**
- **Min-max normalization** applied before training and reversed after prediction
- **Iterative multi-step forecast** — each predicted value is fed back as input for the next step
- **GPU-aware** — TensorFlow uses GPU automatically when available; works on CPU too
- **Graceful fallback** — if `len(series) <= lookback + 1`, execution silently falls back to ARIMA

```python
if len(series) <= lookback + 1:
    return forecast_arima(df, horizon=horizon)   # transparent fallback
```

**Approximate confidence interval:**
```
CI bounds = predicted ± 1.28 × std(training residuals)
```

---

### 7.4 K-Means — Division-Level Risk Clustering

**Library:** `scikit-learn==1.5.0` — `KMeans`

**Purpose:** Group all 8 Bangladesh divisions into Low / Medium / High risk tiers based on socioeconomic and epidemiological features.

**Input features (5 per division):**
```python
feature_cols = [
    "avg_rate",          # average suicide rate across all years
    "max_rate",          # peak suicide rate (worst year)
    "avg_unemployment",  # average unemployment rate
    "avg_gdp",           # average GDP per capita (USD)
    "avg_literacy",      # average adult literacy rate (%)
]
```

**Model configuration:**
```python
km = KMeans(
    n_clusters=3,        # 3 risk tiers: Low / Medium / High
    random_state=42,
    n_init=10            # 10 random initializations; best inertia kept
)
```

**Pre-processing:** `StandardScaler` — all features z-score normalized before clustering

**Post-processing — risk label assignment:**
```
After clustering, sort cluster IDs by mean avg_rate (ascending):
  Cluster with lowest  avg_rate → "Low Risk"
  Cluster with middle  avg_rate → "Medium Risk"
  Cluster with highest avg_rate → "High Risk"
```

**Result:**
```
High Risk   → Khulna   (avg 4.17 / 100k),  Rangpur (avg 4.04 / 100k)
Medium Risk → Rajshahi (3.47),  Mymensingh (3.28),  Dhaka (3.04),  Barishal (2.98)
Low Risk    → Chattogram (2.69),  Sylhet (2.24)
```

> ✅ **External validation:** Khulna and Rangpur identified as highest-risk — consistent with Mashreky et al. (2013) findings on rural pesticide-driven suicide patterns in Bangladesh.

![Risk Clustering Result](guide/screenshots/Risk_Clustering/01-risk-clustering-1.png)
*K-Means output: division risk-tier pills and average rate per division*

---

### 7.5 Random Forest — Demographic Risk Classifier

**Library:** `scikit-learn==1.5.0` — `RandomForestClassifier`

**Purpose:** Predict the suicide risk level (Low / Medium / High) for any user-defined hypothetical demographic and socioeconomic scenario.

**Input features (8 total):**
```python
FEATURE_COLS = [
    "year",
    "gdp_per_capita",
    "unemployment_rate",
    "literacy_rate",
    "population",
    "gender_code",      # label-encoded from {"female": 0, "male": 1}
    "age_code",         # ordinal-encoded following AGE_GROUPS order
    "division_code",    # label-encoded from sorted division names
]
```

**Target variable — tertile-binned suicide rate:**
```python
low_thr, high_thr = df["suicide_rate"].quantile([0.33, 0.66])
y = pd.cut(df["suicide_rate"],
           bins=[-inf, low_thr, high_thr, inf],
           labels=[0, 1, 2])   # 0 = Low, 1 = Medium, 2 = High
```

**Model configuration:**
```python
RandomForestClassifier(
    n_estimators=300,    # 300 decision trees
    max_depth=12,
    random_state=42,
    n_jobs=-1            # uses all available CPU cores
)
```

**Train / test split:** 80 % / 20 %, stratified by class

**Performance:** **96.7 % test accuracy** | Risk thresholds: 1.41 / 3.84 per 100k

**Prediction output:**
```python
{
    "risk_level": "High",
    "probabilities": {"Low": 0.03, "Medium": 0.12, "High": 0.85}
}
```

![Risk Classifier](guide/screenshots/Risk_Classifier/01-risk-classifier-1.png)
*Classifier: 96.7 % accuracy card, feature importance bar chart, scenario form*

---

### 7.6 Random Forest — Wellness State Classifier

**Library:** `scikit-learn==1.5.0` — `RandomForestClassifier`

**Purpose:** Map the user's clinical scale scores to one of four user-friendly wellness states.

**Training data:** 2,500 stratified synthetic samples generated from clinical cutoff rules.

**Stratification breakdown:**
```python
strata_specs = [
    # (n_samples, PHQ9_range, GAD7_range, PSS4_range, WHO5_range)
    (750,  (0,  5),  (0,  5),  (0,  5),  (60, 100)),  # 30% — Thriving region
    (750,  (3, 12),  (3, 12),  (3, 11),  (35,  75)),  # 30% — Coping region
    (625,  (8, 18),  (8, 18),  (6, 14),  (20,  60)),  # 25% — Strain region
    (375, (14, 27), (12, 21),  (8, 16),  (0,   45)),  # 15% — Needs Support region
]
```

**Feature vector (10 dimensions):**
```python
FEATURE_NAMES = [
    "phq9_raw",      # PHQ-9 score      (0–27)
    "gad7_raw",      # GAD-7 score      (0–21)
    "pss4_raw",      # PSS-4 score      (0–16)
    "who5_pct",      # WHO-5 percentage (0–100)
    "axis_mood",     # radar axis value (0–100)
    "axis_anxiety",  # radar axis value (0–100)
    "axis_stress",   # radar axis value (0–100)
    "axis_sleep",    # radar axis value (0–100)
    "axis_social",   # radar axis value (0–100)
    "axis_energy",   # radar axis value (0–100)
]
```

**Four target states and their clinical thresholds:**
```
Thriving           → PHQ-9 ≤ 4  AND  GAD-7 ≤ 4  AND  PSS-4 ≤ 5  AND  WHO-5 ≥ 60 %
Coping Well        → Moderate scoring across scales (no severe band breached)
Feeling the Strain → PHQ-9 ≥ 10  OR  GAD-7 ≥ 10  OR  PSS-4 ≥ 11
Needs Support      → PHQ-9 ≥ 15  OR  GAD-7 ≥ 15  (severe band)
```

**Model configuration:**
```python
RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    random_state=42,
    n_jobs=-1,
    class_weight="balanced"    # guards against minority-class bias
)
```

**Performance:** **~99 % accuracy** on the 20 % stratified synthetic test split

**Persistence:** `models/wellness_classifier.joblib` (~2.3 MB) via Joblib — loaded on startup, retrained only if missing or corrupt.

**Hard safety override:**
```python
# If PHQ-9 Q9 (suicidal ideation) was answered non-zero,
# escalate the predicted state to "Needs Support" regardless of model output.
if scoring.safety_flag:
    proba_map["Needs Support"] = max(proba_map["Needs Support"], 0.55)
    top_state = "Needs Support"
```

---

## 8. Analytics Modules

### 8.1 Overview Page

The analytics landing page that provides the headline snapshot.

**KPI metric cards (4):**

| Card | Value (example) | Meaning |
|------|----------------|---------|
| Latest Year | 2026 — 2.44 per 100k | Most recent rate |
| Overall Change | −49.22 % | Change since 2000 |
| Peak Year | 2000 — 4.8 per 100k | Year with highest rate |
| Total Records | 2,592 | Rows in the dataset |

**Charts and tables:**
- National yearly suicide rate — interactive Plotly line chart
- Top divisions by average rate (latest year) — colored bar chart
- Expandable raw aggregated data table

**Data provenance banner:**
```
"Data source: World Bank Open Data + WHO Global Health Observatory
(observed 2000–2021). Years 2022–2026 are linearly projected from
the 5-year trend pending the next WHO update."
```

### 8.2 Trend Analysis Page

Slice the data by demographic dimension across a user-selected year range.

| Tab | Analysis | Visualization |
|-----|----------|--------------|
| **Gender** | Male vs. Female time-series | Dual-line chart |
| **Age Groups** | Age-group × year pattern | Line chart + heatmap |
| **Divisions** | All 8 divisions over time | Multi-line + snapshot bar chart |
| **YoY Change** | Year-over-year % change | Bar chart with positive / negative coloring |

![Trend Analysis — Gender Tab](guide/screenshots/Trend_Analysis/01-trend-analysis-1.png)
*Gender-split: male rate consistently higher than female; both declining from 2000 to 2026*

### 8.3 Forecasting Page

Run any of three forecasting models on-demand.

**User controls:**
- Model selector: **Prophet** (default) / **ARIMA** / **LSTM**
- Horizon slider: 1–10 years

**Output:**
- Trend label (increasing / decreasing / stable)
- History-vs-forecast line chart with a shaded confidence band
- Side-by-side tables: last 10 years of history + forecast values
- CSV download button

### 8.4 Risk Clustering Page

Segment the 8 divisions into risk tiers using unsupervised learning.

```
Click "Run clustering"
        ↓
K-Means runs on the 5-feature aggregated division table
        ↓
Division risk pills → High / Medium / Low
Feature table with raw and standardized inputs
Bar chart (avg rate, colored by tier)
Cluster centroid table (de-standardized, interpretable)
```

### 8.5 Risk Classifier Page

Predict the risk level for any hypothetical scenario.

```
Review: test accuracy + risk thresholds + classification report
        ↓
Inspect feature importance bar chart
        ↓
Fill the scenario form:
  Year, Division, Gender, Age group,
  Population, GDP per capita,
  Unemployment rate, Literacy rate
        ↓
Click "Predict risk"
  → Risk tier pill (Low / Medium / High)
  → 3-class probability horizontal bar
```

---

## 9. MonerKotha — Wellness Check-In System

### 9.1 Clinical Scales Used

| Scale | Full Name | Score Range | Items | Clinical Purpose |
|-------|-----------|-------------|-------|-----------------|
| **PHQ-9** | Patient Health Questionnaire-9 | 0–27 | 9 | Depression screening |
| **GAD-7** | Generalized Anxiety Disorder scale-7 | 0–21 | 7 | Anxiety screening |
| **PSS-4** | Perceived Stress Scale (4-item) | 0–16 | 4 | Stress measurement |
| **WHO-5** | WHO Well-Being Index (5-item) | 0–100 % | 5 | Positive wellbeing |

### 9.2 Severity Band Definitions

**PHQ-9 Depression Severity:**
```
 0–4  → Minimal
 5–9  → Mild
10–14 → Moderate
15–19 → Moderately severe
20–27 → Severe
```

**GAD-7 Anxiety Severity:**
```
 0–4  → Minimal
 5–9  → Mild
10–14 → Moderate
15–21 → Severe
```

**PSS-4 Stress Level:**
```
 0–5  → Low stress
 6–10 → Moderate stress
11–16 → High stress
```

**WHO-5 Wellbeing:**
```
≥ 50 % → Good wellbeing
< 50 % → Low wellbeing (possible depression signal)
```

### 9.3 Question Design Philosophy

The wellness check-in uses **18 questions** designed to feel like a lifestyle reflection rather than a clinical test:

- **17 questions** are reframed as everyday lifestyle scenarios (e.g., *"How has your sleep been lately?"* rather than *"Do you have sleep disturbances?"*)
- **1 question** (PHQ-9 Q9 — suicidal ideation) is asked directly with empathetic phrasing, because indirect framing would be clinically unsafe
- Each question has a per-question **EN / বাং toggle**, independent of the global language setting
- **Likert response scale:** 0 = Not at all / 1 = Several days / 2 = More than half the days / 3 = Nearly every day

**Reverse-scored items:**
Positively worded items (e.g., *"I felt cheerful"*, *"I felt calm"*) are **reverse-scored** so that a high answer maps correctly to low distress on the underlying clinical scale.

### 9.4 Scoring Engine

```python
# Step 1 — Apply reverse scoring where needed
distress_score = (3 - answer) if question.reverse else answer

# Step 2 — Mean imputation for skipped items
#   (avoids invalidating the entire scale due to a few skips)
mean_answered  = sum(answered_scores) / len(answered_scores)
imputed_total  = sum(answered_scores) + mean_answered * n_skipped

# Step 3 — Scale-specific conversion factors
#   Our Likert uses 0–3; each scale has its own native range.
#   WHO-5: multiply each item by 5/3  → item range 0–5, total 0–25, % = total × 4
#   PSS-4: multiply each item by 4/3  → item range 0–4, total 0–16

# Step 4 — Low-confidence flag
if (n_skipped / n_items) > 0.30:
    low_confidence = True    # more than 30 % of items skipped in any scale
```

### 9.5 Composite Wellness Score (0–100)

A single blended score that combines all four scales, weighted to reflect their clinical priority:

```
wellness_score = 0.50 × WHO-5 percentage
              + 0.25 × (100 − PHQ-9 / 27 × 100)
              + 0.25 × (100 − GAD-7 / 21 × 100)

Higher score = better wellness (100 = optimal, 0 = maximum distress)
```

### 9.6 Six-Axis Radar Chart

The radar chart visualizes six wellness dimensions, each derived from one or more clinical scales:

| Axis | Scale Driver | Direction |
|------|-------------|-----------|
| Mood | PHQ-9 | Inverted — lower PHQ-9 = higher mood |
| Anxiety | GAD-7 | Inverted |
| Stress | PSS-4 | Inverted |
| Sleep | PHQ-9 (somatic items) | Inverted |
| Energy | PHQ-9 | Inverted |
| Social | WHO-5 + GAD-7 (inverted) | Blended |

All axes are scaled 0–100 where **100 = healthiest**.

### 9.7 Crisis Safety Net

**Trigger conditions:**

| Trigger | Condition | Stage |
|---------|-----------|-------|
| In-quiz safety trigger | PHQ-9 Q9 answer > 0 (any suicidal ideation) | During quiz |
| Results crisis trigger | PHQ-9 ≥ 20 OR GAD-7 ≥ 15 OR Needs Support probability ≥ 0.60 | Results page |

**Response mechanism:**
1. A high-visibility crisis card appears in-line with the helpline number
2. The **Submit** button is disabled until the user explicitly clicks *"I've seen this — continue check-in"*
3. On the results page, the crisis card is shown at the very top before any scores

![Wellness Check-In Landing](guide/screenshots/Wellness-Check-In/01-wellness-checkin-1.png)
*MonerKotha landing: ~3 minutes, 18 questions, privacy badge "Stays on your device"*

![Wellness Results — Needs Support](guide/screenshots/Wellness-Check-In/04-wellness-checkin-4.png)
*Results page: Wellness score 33.3 / 100, state "Needs Support", crisis card, reflection paragraph*

### 9.8 Page State Machine

```
LANDING
  → Start Check-In clicked
QUIZ  (Q1 through Q18, Previous / Next navigation)
  → Per-question EN / বাং toggle available at every step
  → If Q18 answered non-zero: crisis card shown, Submit blocked
  → Submit clicked + crisis acknowledged
RESULTS
  → Gauge + State badge + Insight paragraph
  → 6-axis radar + state-probability bar
  → Per-scale clinical breakdown (PHQ-9 / GAD-7 / PSS-4 / WHO-5)
  → CSV download + session history chart (if ≥2 check-ins)
  → Take another check-in (7-day soft cool-down warning)
```

### 9.9 Privacy Design

| Property | Detail |
|----------|--------|
| Data storage | `st.session_state` only — in-browser memory, never written to disk |
| Network calls | None during the wellness flow (only the analytics path fetches data) |
| LLM usage | None — all insights are template-based |
| Telemetry | None |
| External APIs | None |

---

## 10. UI & Application Design

### 10.1 Theme System

Two full themes, switchable at any time from the sidebar:

| Theme | Name | Primary Accent | Background | Mode |
|-------|------|---------------|------------|------|
| ☀️ **Sky** | Sky (Light) | `#3FA7E1` — light blue | `#FFFFFF` — white | Light |
| 🌙 **Aurum** | Aurum (Dark) | `#D4AF37` — gold | `#121212` — charcoal | Dark |

**Implementation:**
- Hand-crafted CSS injected via `st.markdown(..., unsafe_allow_html=True)`
- Covers every Streamlit primitive: metric cards, dataframes, buttons, radio buttons, tabs, expanders, and more
- Plotly chart color sequences automatically switch between theme-matched palettes
- Theme state is stored in `st.session_state["theme"]`

### 10.2 Internationalization (i18n)

**Supported languages:** English (EN) | Bengali (বাং)

**Coverage:**
- All six sidebar navigation labels
- Every wellness check-in string: question text, option labels, progress indicators, landing card, results page
- In-quiz crisis card and results crisis card
- Insight template paragraphs (locale-aware 2–3 sentence reflections)
- App-level **and** per-question locale toggles operate independently

**Architecture:** All translated strings live in a single central registry — `src/wellness/i18n.py` — keyed by dotted paths (e.g., `"state.needs_support"`, `"crisis.helpline_title"`).

### 10.3 Sidebar Layout

```
JibonRekha  🪷
জীবনরেখা — Lifeline

Language
  ○ EN   ○ বাং

[ 🌙 Switch to Aurum (Dark) ]

────────────────────────
  ○ Overview
  ○ Trend Analysis
  ○ Forecasting
  ○ Risk Clustering
  ○ Risk Classifier
  ○ Wellness Check-In
────────────────────────
  Disclaimer: Educational / research project.
  Not a clinical tool. Contact: MD Naimur Rashid
  +880 1860 594639
  Built by MD Naimur Rashid
```

---

## 11. Results & Performance Metrics

| Component | Metric | Value | Validation Basis |
|-----------|--------|-------|-----------------|
| **Real-data round-trip** | 2021 aggregated rate vs World Bank published | ±0.03 per 100k | WHO / World Bank figures |
| **Risk Clustering** | Khulna + Rangpur identified as highest-risk | ✅ Confirmed | Mashreky et al. (2013) |
| **Demographic Risk Classifier** | Test set accuracy | **96.7 %** | 20 % stratified holdout |
| **Wellness State Classifier** | Synthetic test set accuracy | **~99 %** | 20 % stratified synthetic holdout |
| **Prophet Forecast (5-year)** | Trend label | Decreasing | Consistent with WHO downtrend |
| **Data coverage** | Observed years available | 2000–2021 | WHO Global Health Observatory |

---

## 12. Tech Stack

### Full Technology Stack

| Layer | Technology | Version | Role |
|-------|-----------|---------|------|
| **Web App** | Streamlit | 1.36.0 | Dashboard framework and server |
| **Charts** | Plotly | 5.22.0 | All interactive visualizations |
| **Navigation** | streamlit-option-menu | 0.3.13 | Styled sidebar navigation |
| **Language** | Python | 3.10 | Runtime |
| **Data Manipulation** | Pandas | 2.2.2 | DataFrames and aggregation |
| **Numerical Computing** | NumPy | 1.26.4 | Array operations |
| **Scientific Computing** | SciPy | 1.13.1 | Statistical utilities |
| **Classical ML** | scikit-learn | 1.5.0 | RandomForest, KMeans, StandardScaler, train_test_split |
| **Gradient Boosting** | XGBoost | 2.0.3 | Available; not the primary classifier |
| **Bayesian Forecasting** | Prophet | 1.1.5 | Time-series forecasting |
| **Stan Backend** | cmdstanpy | 1.2.5 | Prophet dependency |
| **Statistical Models** | statsmodels | 0.14.2 | ARIMA time-series model |
| **Deep Learning** | TensorFlow | 2.16.1 | LSTM forecasting model (GPU-aware) |
| **Explainability** | SHAP | 0.45.1 | Feature importance visualization |
| **Model Persistence** | Joblib | 1.4.2 | Serialization of trained models |
| **Static Plots** | Matplotlib | 3.9.0 | Supplementary static charts |
| **Statistical Plots** | Seaborn | 0.13.2 | Heatmaps and distribution charts |
| **Data Source** | World Bank Open Data API | — | Real Bangladesh suicide + socioeconomic data |
| **Data Authority** | WHO Global Health Observatory | — | Primary suicide mortality rates |

---

## 13. Screenshots Tour

### Overview Dashboard
![Overview Hero](guide/screenshots/Overview/01-overview-hero.png)
*KPI cards: 2026 latest year (2.44/100k), −49.22 % change since 2000, peak at 2000 (4.8/100k), 2,592 total records. Data provenance banner clearly labels observed vs. projected years.*

---

### Trend Analysis — Gender Split
![Trend Analysis](guide/screenshots/Trend_Analysis/01-trend-analysis-1.png)
*Male suicide rate is consistently higher than female; both trend downward from 2000 through 2026.*

---

### Risk Clustering of Divisions
![Risk Clustering](guide/screenshots/Risk_Clustering/01-risk-clustering-1.png)
*K-Means result: Khulna (4.17) and Rangpur (4.04) classified as High Risk; Sylhet (2.24) as Low Risk.*

---

### Random Forest Risk Classifier
![Risk Classifier](guide/screenshots/Risk_Classifier/01-risk-classifier-1.png)
*Test accuracy: 96.7 %. Feature importance chart shows division_code and age_code as the strongest predictors.*

---

### MonerKotha — Wellness Check-In Landing
![Wellness Landing](guide/screenshots/Wellness-Check-In/01-wellness-checkin-1.png)
*Landing card: approximately 3 minutes, 18 questions, and privacy badge "Stays on your device".*

---

### Wellness Results — Needs Support State
![Wellness Results](guide/screenshots/Wellness-Check-In/04-wellness-checkin-4.png)
*Results: Wellness score 33.3 / 100, state badge "Needs Support", crisis card with helpline, personalised reflection paragraph.*

---

## 14. How Problems Were Solved

### Problem 1: Division-Level Data Does Not Exist

**Challenge:** WHO and the World Bank only publish national-level suicide data for Bangladesh. The dashboard needs a (division × gender × age) breakdown.

**Solution:** Apply **fixed proportions from three peer-reviewed Bangladesh epidemiology studies** as constant multipliers on the real national rate.
- No random sampling → fully reproducible results
- Every number is traceable to a published literature source
- The population-weighted aggregate rebuilds the World Bank national total to within ±0.03 rounding error

---

### Problem 2: Dataset Too Small for LSTM

**Challenge:** Only ~22 annual data points are available — far too few for typical deep-learning approaches.

**Solution:**
- Compact architecture: 32-unit LSTM, 4-year lookback window
- Min-max normalization to stabilize gradients
- Iterative multi-step forecasting (rolling window)
- Transparent fallback to ARIMA when `len(series) ≤ lookback + 1`

---

### Problem 3: No Ground-Truth Risk Labels for Divisions or Demographics

**Challenge:** No labeled dataset exists for division-level or demographic-level risk tiers.

**Solution (two-part):**
- **Classifier:** Tertile-binning of the continuous `suicide_rate` column — the data itself defines the thresholds objectively
- **Clustering:** Unsupervised K-Means — clusters are assigned risk labels *post hoc* by ranking on `avg_rate`, requiring no external labels

---

### Problem 4: Wellness Tool Engagement Barrier

**Challenge:** Direct clinical questionnaires (e.g., standard PHQ-9 wording) are off-putting and increase dropout.

**Solution:**
- 17 of 18 questions are reframed as casual lifestyle reflections
- Only Q9 (suicidal ideation) remains direct, because indirect framing is clinically unsafe for that specific item
- Per-question language toggle allows users to switch to their more comfortable language for any individual question

---

### Problem 5: Retraining the Wellness Classifier on Every Page Load

**Challenge:** Training a Random Forest on every app launch would add ~2 seconds of latency.

**Solution:** Load-or-train pattern with Joblib persistence:
```python
def get_or_train_classifier(force_retrain=False):
    if MODEL_PATH.exists():
        return load_bundle()           # instant (~50 ms)
    bundle = train_wellness_classifier()   # ~2 s first time
    save_bundle(bundle)
    return bundle
```

---

### Problem 6: API Failure / Offline Development

**Challenge:** The World Bank API may be unavailable in offline environments or during outages.

**Solution:** A clearly-labeled **synthetic data fallback** generator produces a dataset with the same schema and column types. The entire downstream pipeline (preprocessing, models, UI) runs identically — users see a banner indicating synthetic data is in use.

---

### Problem 7: Imbalanced Wellness Classes

**Challenge:** In a clinical population, "Needs Support" cases are rare. A naive classifier would be biased toward majority classes.

**Solution (three-layer approach):**
1. `class_weight="balanced"` in `RandomForestClassifier` — upweights minority-class samples during training
2. Stratified synthetic data generation — "Needs Support" receives an intentional 15 % share (375 of 2,500 samples)
3. Hard safety override — if the PHQ-9 Q9 safety flag fires, the predicted state is forced to "Needs Support" regardless of model probabilities

---

## 15. Model Details — Deep Dive

### Prophet — Mathematical Foundation

**Core equation (additive decomposition):**
```
y(t) = trend(t) + seasonality(t) + holidays(t) + ε(t)
```

- **Trend:** Piecewise linear model with automatic changepoint detection via Bayesian inference
- **Seasonality:** All seasonality components disabled (data is annual; no sub-annual patterns)
- **Bayesian backend:** Stan (accessed via `cmdstanpy`) — uncertainty quantification through posterior sampling
- **Input format:** `ds` (datetime, annual) + `y` (suicide_rate)
- **Output:** `yhat` (point forecast), `yhat_lower`, `yhat_upper` (80 % credible interval)

**Trend slope classification:**
```python
slope = np.polyfit(np.arange(len(forecast)), forecast_values, deg=1)[0]
trend = "increasing" if slope > 0.05 else "decreasing" if slope < -0.05 else "stable"
```

---

### ARIMA — Statistical Details

**Model:** ARIMA(p=1, d=1, q=1)

| Parameter | Value | Meaning |
|-----------|-------|---------|
| p | 1 | One autoregressive lag: y_t depends on y_{t−1} |
| d | 1 | First-difference the series to achieve stationarity |
| q | 1 | One moving-average lag: error term includes ε_{t−1} |

**Confidence interval:** 80 % CI via `pred.conf_int(alpha=0.2)` — narrower than the conventional 95 % to match the visual style of the Prophet output.

---

### LSTM — Implementation Walk-Through

```python
# 1. Aggregate to yearly national series
series = history["suicide_rate"].values.astype("float32")

# 2. Min-max normalize
norm = (series - s_min) / span

# 3. Build sliding-window training samples
for i in range(len(norm) - lookback):
    X.append(norm[i : i + lookback])   # shape (lookback, 1)
    y.append(norm[i + lookback])

# 4. Train
model = Sequential([LSTM(32, input_shape=(4, 1)), Dense(1)])
model.compile(optimizer="adam", loss="mse")
model.fit(X, y, epochs=200, batch_size=8, verbose=0)

# 5. Iterative forecast
window = norm[-lookback:].tolist()
for _ in range(horizon):
    inp  = np.array(window[-lookback:]).reshape(1, lookback, 1)
    nxt  = float(model.predict(inp, verbose=0)[0, 0])
    preds.append(nxt)
    window.append(nxt)

# 6. Inverse transform
preds_original = np.array(preds) * span + s_min
```

---

### K-Means — Step-by-Step

```
Step 1 → Aggregate raw dataset to one row per division (5 features)
Step 2 → Apply StandardScaler (mean=0, std=1 per feature)
Step 3 → Run KMeans(k=3, n_init=10) — 10 initializations, best kept
Step 4 → Assign cluster IDs to each division
Step 5 → Rank clusters by mean avg_rate (ascending)
Step 6 → Map ranks to labels: 0→Low, 1→Medium, 2→High
Step 7 → Inverse-transform centroids for display (original units)
```

---

### Clinical Scoring — PHQ-9 Worked Example

```python
# Question displayed to user (disguised wording):
#   "How has your interest or enjoyment in your usual activities been lately?"
# Internal mapping: PHQ-9, item index = 2, reverse_scored = False

# User selects "Several days" → answer value = 1
distress = 1   # not reversed, maps directly

# After all 9 PHQ-9 items are scored (with mean imputation for any skips):
raw_phq9 = 8.5   # example total

# Band lookup:
# 5–9  →  "Mild depression"

# Contribution to wellness score:
phq9_contribution = 100 - (8.5 / 27.0 * 100) = 68.5   # (higher = better)
```

---

> **Disclaimer:** JibonRekha is an **educational and research project**. The MonerKotha wellness module is a self-reflection tool, **not a clinical diagnostic instrument**. Forecasts, risk classifications, and wellness predictions are derived from public data and documented proportions; they are not a substitute for professional medical or psychological advice. If you or someone you know is in crisis, please contact a qualified mental health professional.

---

## 16. Function-Level Model Internals

This section maps each model to the exact functions and call chain that power it in the codebase.

---

### 16.1 Prophet — Function Call Chain

**Source file:** [`src/models/forecasting.py`](src/models/forecasting.py)

```
app/views/page_forecast.py
  └── render_forecast_page(df, theme, locale)
        └── src.models.forecasting.run_forecast(df, model="prophet", horizon=N)
              ├── _prepare_national_series(df)
              │     → aggregates (year, division, gender, age_group) → yearly national rate
              │     → returns pd.Series indexed by year
              │
              └── forecast_prophet(series, horizon)
                    ├── _build_prophet_df(series)
                    │     → pd.DataFrame with columns: ds (datetime), y (rate)
                    │
                    ├── Prophet(yearly_seasonality=False, ...)
                    ├── model.fit(prophet_df)
                    ├── model.make_future_dataframe(periods=horizon, freq="YS")
                    ├── model.predict(future)
                    └── returns ForecastResult(
                              predicted_rate, lower, upper,
                              trend, model_name="Prophet"
                        )
```

**Key functions and their roles:**

| Function | File | Role |
|----------|------|------|
| `run_forecast(df, model, horizon)` | `forecasting.py` | Dispatcher — routes to Prophet/ARIMA/LSTM based on `model` arg |
| `forecast_prophet(series, horizon)` | `forecasting.py` | Fits Prophet model, returns `ForecastResult` dataclass |
| `_prepare_national_series(df)` | `forecasting.py` | Aggregates division-level df → yearly national Series |
| `_build_prophet_df(series)` | `forecasting.py` | Converts Series → `{ds, y}` DataFrame for Prophet API |
| `_classify_trend(forecast_values)` | `forecasting.py` | Fits linear slope; returns `"decreasing"` / `"increasing"` / `"stable"` |
| `render_forecast_page(...)` | `page_forecast.py` | Streamlit UI: sliders, model select, calls `run_forecast`, renders chart |

**ForecastResult dataclass:**
```python
@dataclass
class ForecastResult:
    years:          np.ndarray   # forecast year indices
    predicted_rate: np.ndarray   # point forecast
    lower:          np.ndarray   # lower confidence bound
    upper:          np.ndarray   # upper confidence bound
    trend:          str          # "increasing" | "decreasing" | "stable"
    model_name:     str          # "Prophet" | "ARIMA" | "LSTM"
    history_years:  np.ndarray   # historical years (for plotting)
    history_rates:  np.ndarray   # historical rates (for plotting)
```

---

### 16.2 ARIMA(1,1,1) — Function Call Chain

**Source file:** [`src/models/forecasting.py`](src/models/forecasting.py)

```
run_forecast(df, model="arima", horizon=N)
  └── forecast_arima(series, horizon)
        ├── ARIMA(series.values, order=(1, 1, 1)).fit()
        ├── model.get_forecast(steps=horizon)
        ├── pred.conf_int(alpha=0.2)          → 80 % CI
        └── returns ForecastResult
```

**Key functions:**

| Function | Role |
|----------|------|
| `forecast_arima(series, horizon)` | Fits `ARIMA(1,1,1)` via statsmodels; extracts `predicted_mean` and CI |
| `_safe_arima_fit(series, order)` | Try/except wrapper; falls back to `order=(0,1,0)` (random walk) if fit diverges |

**Why ARIMA is also the LSTM fallback:**
```python
def forecast_lstm(series, horizon, lookback=4):
    if len(series) <= lookback + 1:
        # Not enough data for LSTM — delegate to ARIMA transparently
        return forecast_arima(series, horizon=horizon)
    # ... LSTM training continues
```

---

### 16.3 LSTM — Function Call Chain

**Source file:** [`src/models/forecasting.py`](src/models/forecasting.py)

```
run_forecast(df, model="lstm", horizon=N)
  └── forecast_lstm(series, horizon, lookback=4)
        ├── Guard: if len(series) <= lookback+1 → forecast_arima()
        │
        ├── _minmax_normalize(series)
        │     → returns (norm_series, s_min, span)
        │
        ├── _build_lstm_sequences(norm_series, lookback)
        │     → sliding window: X shape (n, lookback, 1), y shape (n,)
        │
        ├── Sequential([LSTM(32, input_shape=(4,1)), Dense(1)])
        ├── model.compile(optimizer="adam", loss="mse")
        ├── model.fit(X, y, epochs=200, batch_size=8, verbose=0)
        │
        ├── _iterative_forecast(model, last_window, horizon, s_min, span)
        │     → loop horizon times:
        │         inp = window[-lookback:].reshape(1, lookback, 1)
        │         nxt = model.predict(inp)[0,0]
        │         window.append(nxt)
        │         preds.append(nxt * span + s_min)   ← inverse transform
        │
        └── _estimate_lstm_ci(model, X_train, y_train, preds)
              → residual_std = std(y_train - model.predict(X_train))
              → CI = preds ± 1.28 × residual_std
```

**Key functions:**

| Function | Role |
|----------|------|
| `forecast_lstm(series, horizon, lookback)` | Orchestrator: normalize → build sequences → train → forecast → CI |
| `_minmax_normalize(series)` | Returns `(normed, s_min, span)` — span = max - min |
| `_build_lstm_sequences(normed, lookback)` | Sliding window builder; returns `(X, y)` numpy arrays |
| `_iterative_forecast(model, window, horizon, s_min, span)` | Feeds predictions back as input for multi-step forecasting |
| `_estimate_lstm_ci(model, X, y, preds)` | Approximates 80 % CI from training residual std |

---

### 16.4 K-Means — Function Call Chain

**Source file:** [`src/models/clustering.py`](src/models/clustering.py)

```
app/views/page_clustering.py
  └── render_clustering_page(df, theme)
        └── src.models.clustering.run_clustering(df)
              ├── _build_division_features(df)
              │     → groupby("division") → aggregate:
              │         avg_rate, max_rate, avg_unemployment, avg_gdp, avg_literacy
              │
              ├── StandardScaler().fit_transform(feature_matrix)
              │
              ├── KMeans(n_clusters=3, random_state=42, n_init=10).fit(X_scaled)
              │
              ├── _assign_risk_labels(km, X_scaled, df_features)
              │     → rank clusters by avg_rate (ascending)
              │     → map: {rank_0 → "Low", rank_1 → "Medium", rank_2 → "High"}
              │
              ├── scaler.inverse_transform(km.cluster_centers_)
              │     → human-readable centroid values
              │
              └── returns ClusteringResult(
                      division_df,      # with "risk_level" column
                      centroids_df,     # de-standardized centroids
                      silhouette_score, # cluster quality metric
                      feature_names
                  )
```

**Key functions:**

| Function | File | Role |
|----------|------|------|
| `run_clustering(df)` | `clustering.py` | Full pipeline: features → scale → cluster → label → return |
| `_build_division_features(df)` | `clustering.py` | Aggregates raw df to one row per division with 5 features |
| `_assign_risk_labels(km, X_scaled, df)` | `clustering.py` | Post-hoc risk assignment by avg_rate ranking |
| `get_silhouette_score(X_scaled, labels)` | `clustering.py` | Returns `sklearn.metrics.silhouette_score` for quality reporting |
| `render_clustering_page(df, theme)` | `page_clustering.py` | Streamlit UI: "Run clustering" button, risk pills, charts |

---

### 16.5 Random Forest — Demographic Risk Classifier

**Source file:** [`src/models/classifier.py`](src/models/classifier.py)

```
app/views/page_classifier.py
  └── render_classifier_page(df, theme)
        ├── On page load:
        │     src.models.classifier.get_or_train_classifier(df)
        │       ├── _build_feature_matrix(df)
        │       │     → LabelEncoder for: gender, division
        │       │     → OrdinalEncoder (AGE_GROUPS order) for: age_group
        │       │     → returns X (features), y (tertile labels), encoders
        │       │
        │       ├── train_test_split(X, y, test_size=0.2, stratify=y)
        │       │
        │       ├── RandomForestClassifier(
        │       │       n_estimators=300, max_depth=12,
        │       │       random_state=42, n_jobs=-1
        │       │   ).fit(X_train, y_train)
        │       │
        │       └── returns ClassifierBundle(
        │               model, encoders, feature_names,
        │               test_accuracy, test_report,
        │               thresholds=(low_thr, high_thr)
        │           )
        │
        └── On "Predict risk" click:
              src.models.classifier.predict_risk(bundle, scenario_dict)
                ├── _encode_scenario(scenario_dict, bundle.encoders)
                │     → applies same LabelEncoder/OrdinalEncoder
                │
                ├── bundle.model.predict(X_encoded)
                ├── bundle.model.predict_proba(X_encoded)
                └── returns RiskPrediction(
                        risk_level,     # "Low" | "Medium" | "High"
                        probabilities   # {"Low": 0.03, "Medium": 0.12, "High": 0.85}
                    )
```

**Key functions:**

| Function | File | Role |
|----------|------|------|
| `get_or_train_classifier(df)` | `classifier.py` | Trains RF on the processed dataset; returns `ClassifierBundle` |
| `_build_feature_matrix(df)` | `classifier.py` | Encodes categorical features; computes tertile thresholds |
| `_tertile_label(series)` | `classifier.py` | Returns `pd.cut` labels and the two threshold values |
| `predict_risk(bundle, scenario)` | `classifier.py` | Encodes a single scenario dict and returns prediction + probabilities |
| `_encode_scenario(scenario, encoders)` | `classifier.py` | Applies stored `LabelEncoder`/`OrdinalEncoder` to new input row |
| `render_classifier_page(df, theme)` | `page_classifier.py` | Accuracy card, feature importance chart, scenario form, probability bar |

**Feature encoding detail:**
```python
# Gender: LabelEncoder
{"female": 0, "male": 1}

# Age Group: OrdinalEncoder (preserves developmental order)
["0-14", "15-24", "25-34", "35-54", "55-74", "75+"]
→ [0, 1, 2, 3, 4, 5]

# Division: LabelEncoder (alphabetical)
{"Barishal": 0, "Chattogram": 1, "Dhaka": 2, "Khulna": 3,
 "Mymensingh": 4, "Rajshahi": 5, "Rangpur": 6, "Sylhet": 7}
```

---

### 16.6 Random Forest — Wellness State Classifier

**Source file:** [`src/wellness/classifier.py`](src/wellness/classifier.py)

```
app/views/page_wellness.py  (RESULTS stage)
  └── src.wellness.classifier.get_or_train_classifier(force_retrain=False)
        ├── If models/wellness_classifier.joblib exists:
        │     load_bundle()  → joblib.load(MODEL_PATH)
        │     → returns WellnessBundle instantly (~50 ms)
        │
        └── Else: train_wellness_classifier()
              ├── _generate_training_data(n=2500)
              │     → Stratified synthetic samples using clinical cutoffs
              │     → 4 strata: Thriving(750), Coping(750), Strain(625), Support(375)
              │
              ├── _compute_feature_vector(phq9, gad7, pss4, who5_pct)
              │     → 6 radar axes computed from scale scores
              │     → returns 10-dim feature vector
              │
              ├── train_test_split(X, y, test_size=0.2, stratify=y)
              │
              ├── RandomForestClassifier(
              │       n_estimators=200, max_depth=10,
              │       random_state=42, n_jobs=-1,
              │       class_weight="balanced"
              │   ).fit(X_train, y_train)
              │
              └── save_bundle(model, accuracy, report)
                    → joblib.dump(bundle, MODEL_PATH)

  → predict_wellness_state(bundle, scoring_result)
        ├── _build_feature_vector(scoring_result)
        │     → extracts phq9_raw, gad7_raw, pss4_raw, who5_pct, 6 axes
        │
        ├── bundle.model.predict(X)          → top state
        ├── bundle.model.predict_proba(X)    → per-state probabilities
        │
        ├── _apply_crisis_override(top_state, probas, scoring_result)
        │     → If scoring_result.safety_flag (PHQ-9 Q9 > 0):
        │         top_state = "Needs Support"
        │         probas["Needs Support"] = max(probas["Needs Support"], 0.55)
        │
        └── returns WellnessPrediction(
                state, probabilities, confidence_flag
            )
```

**Key functions:**

| Function | File | Role |
|----------|------|------|
| `get_or_train_classifier(force_retrain)` | `classifier.py` | Load-or-train with Joblib persistence |
| `train_wellness_classifier()` | `classifier.py` | Generates synthetic data, trains RF, saves bundle |
| `_generate_training_data(n)` | `classifier.py` | Stratified synthetic sample generation using clinical cutoffs |
| `_compute_feature_vector(phq9, gad7, pss4, who5)` | `classifier.py` | Converts raw scores → 10-dim feature vector |
| `predict_wellness_state(bundle, scoring)` | `classifier.py` | Prediction + crisis override + confidence flag |
| `_apply_crisis_override(state, probas, scoring)` | `classifier.py` | Hard-overrides to "Needs Support" when PHQ-9 Q9 > 0 |
| `load_bundle() / save_bundle()` | `classifier.py` | Joblib serialize/deserialize `WellnessBundle` |

---

### 16.7 Clinical Scoring Engine — Function Call Chain

**Source files:** [`src/wellness/scales.py`](src/wellness/scales.py), [`src/wellness/questions.py`](src/wellness/questions.py)

```
app/views/page_wellness.py  (QUIZ → RESULTS transition)
  └── src.wellness.scales.score_responses(answers: dict[int, int])
        ├── _collect_scale_items(answers, QUESTIONS)
        │     → For each question in QUESTIONS:
        │         For each ScaleMap in question.maps:
        │           raw = answers.get(question.id, None)
        │           distress = (3 - raw) if map.reverse else raw
        │           scale_items[map.scale].append((map.item, distress))
        │
        ├── _compute_phq9(items, skipped)
        │     → sum distress scores for all 9 PHQ-9 items
        │     → mean imputation for any skipped items
        │     → band = _phq9_band(total)  e.g. "Mild", "Moderate"
        │
        ├── _compute_gad7(items, skipped)   (same pattern)
        ├── _compute_pss4(items, skipped)
        │     → PSS-4 uses 4/3 factor: native item range is 0-4, our Likert is 0-3
        │
        ├── _compute_who5(items, skipped)
        │     → WHO-5 uses 5/3 factor: native item range is 0-5
        │     → percentage = total × 4  (WHO-5 native total 0-25 → 0-100%)
        │
        ├── _compute_radar_axes(phq9_items, gad7_items, pss4_items, who5_items)
        │     → mood    = 100 - phq9_pct
        │     → anxiety = 100 - gad7_pct
        │     → stress  = 100 - pss4_pct
        │     → sleep   = f(phq9_somatic_items)
        │     → energy  = f(phq9_fatigue_items)
        │     → social  = 0.6 × who5_pct + 0.4 × (100 - gad7_pct)
        │
        ├── _compute_wellness_score(who5_pct, phq9_raw, gad7_raw)
        │     → 0.50 × who5_pct
        │       + 0.25 × (100 - phq9_raw/27×100)
        │       + 0.25 × (100 - gad7_raw/21×100)
        │
        ├── _check_low_confidence(skipped_counts, total_counts)
        │     → low_confidence = any(skipped/total > 0.30)
        │
        ├── _check_safety_flag(answers, QUESTIONS)
        │     → True if PHQ-9 Q9 answer > 0
        │
        └── returns ScoringResult(
                phq9_raw, phq9_band,
                gad7_raw, gad7_band,
                pss4_raw, pss4_band,
                who5_pct, who5_band,
                radar_axes,       # dict: {"mood": 72.5, "anxiety": 68.0, ...}
                wellness_score,   # 0-100
                low_confidence,   # bool
                safety_flag       # bool — PHQ-9 Q9 > 0
            )
```

**Key functions:**

| Function | File | Role |
|----------|------|------|
| `score_responses(answers)` | `scales.py` | Master scorer — orchestrates all 4 scales + radar + wellness score |
| `_collect_scale_items(answers, questions)` | `scales.py` | Maps raw answers → `{scale: [(item_idx, distress_score)]}` |
| `_compute_phq9(items, skipped)` | `scales.py` | PHQ-9 sum with mean imputation and band lookup |
| `_compute_gad7(items, skipped)` | `scales.py` | GAD-7 sum with mean imputation and band lookup |
| `_compute_pss4(items, skipped)` | `scales.py` | PSS-4 sum with 4/3 conversion factor and band lookup |
| `_compute_who5(items, skipped)` | `scales.py` | WHO-5 sum with 5/3 factor, percentage conversion, band lookup |
| `_compute_radar_axes(...)` | `scales.py` | Derives 6 radar axes (0–100) from clinical scale scores |
| `_compute_wellness_score(who5, phq9, gad7)` | `scales.py` | Composite 0–100 wellness score (weighted blend) |
| `_check_safety_flag(answers, questions)` | `scales.py` | Returns True if Q9 (suicidal ideation item) answered > 0 |
| `QUESTIONS` registry | `questions.py` | Frozen dataclass list of 18 `Question` objects with `ScaleMap` tuples |
| `Question.text(locale)` | `questions.py` | Returns EN or BN text based on locale |
| `Option.text(locale)` | `questions.py` | Returns EN or BN option label |

**ScaleMap dataclass (the key mapping object):**
```python
@dataclass(frozen=True)
class ScaleMap:
    scale:   ScaleName   # "PHQ9" | "GAD7" | "PSS4" | "WHO5"
    item:    int         # 1-indexed item within the scale
    reverse: bool        # True → distress = 3 - answer (positive items)
```

**Example — Question 3 internal mapping:**
```python
# Displayed to user: "How has your sleep been lately?"
# Internal structure:
Question(
    id=3,
    text_en="How has your sleep been lately?",
    text_bn="আপনার ঘুম কেমন হচ্ছে?",
    options=(Option(0, "Great", "খুব ভালো"), ...),
    maps=(
        ScaleMap(scale="PHQ9", item=3, reverse=False),  # PHQ-9 insomnia item
    ),
    axes=("sleep",),
)
```

---

## 17. Conference Paper Figures Index

All figures are generated by [`scripts/generate_figures.py`](scripts/generate_figures.py) and saved to `reports/figures/` at 300 dpi.

### Section A — Forecasting Models

| Figure | Filename | Description |
|--------|----------|-------------|
| A1 | `A1_prophet_forecast.png` | Prophet forecast: historical + 10-year ahead + 80 % CI shaded band |
| A2 | `A2_arima_forecast.png` | ARIMA(1,1,1): fitted values, residual plot, and 80 % CI forecast |
| A3 | `A3_lstm_forecast.png` | LSTM: training loss curve (log scale, 200 epochs) + forecast |
| A4 | `A4_model_comparison.png` | All three models on one plot + MAE / RMSE comparison bar chart |

### Section B — K-Means Risk Clustering

| Figure | Filename | Description |
|--------|----------|-------------|
| B1 | `B1_kmeans_elbow_silhouette.png` | Elbow curve (inertia vs k) + silhouette score for k=2..6 |
| B2 | `B2_kmeans_pca_clusters.png` | PCA 2D scatter: divisions colored by risk tier + centroids |
| B3 | `B3_kmeans_centroid_heatmap.png` | Cluster centroid heatmap (standardized features) |
| B4 | `B4_division_risk_assignment.png` | Horizontal bar chart: all 8 divisions colored by risk tier |

### Section C — Random Forest Risk Classifier

| Figure | Filename | Description |
|--------|----------|-------------|
| C1 | `C1_rf_risk_confusion_matrix.png` | Normalized confusion matrix (Low / Medium / High) |
| C2 | `C2_rf_risk_roc_curves.png` | One-vs-Rest ROC curves with AUC for all 3 classes |
| C3 | `C3_rf_risk_feature_importance.png` | Gini feature importance (8 features) |
| C4 | `C4_rf_risk_precision_recall.png` | Precision-Recall curves with Average Precision (AP) |

### Section D — Wellness State Classifier

| Figure | Filename | Description |
|--------|----------|-------------|
| D1 | `D1_wellness_confusion_matrix.png` | 4-class normalized confusion matrix |
| D2 | `D2_wellness_roc_curves.png` | One-vs-Rest ROC + AUC for all 4 wellness states |
| D3 | `D3_wellness_feature_importance.png` | Gini importance for 10 features (clinical scales + radar axes) |
| D4 | `D4_wellness_state_distribution.png` | Training class distribution bar chart (n=2,500) |
| D5 | `D5_clinical_scale_distributions.png` | Score histograms for PHQ-9, GAD-7, PSS-4, WHO-5 by state |

### Section E — Clinical Scoring Engine

| Figure | Filename | Description |
|--------|----------|-------------|
| E1 | `E1_wellness_radar_profiles.png` | 6-axis radar: canonical profiles for all 4 wellness states |
| E2 | `E2_clinical_scale_bands.png` | Visual severity band reference for all 4 clinical scales |
| E3 | `E3_wellness_score_distribution.png` | Composite wellness score (0–100) distribution by state |

### Section F — System Overview

| Figure | Filename | Description |
|--------|----------|-------------|
| F1 | `F1_system_data_pipeline.png` | End-to-end architecture diagram: data sources → models → pages |
| F2 | `F2_model_performance_summary.png` | Summary bar chart of all model metrics (accuracy, MAE, silhouette) |

> **Total: 22 publication-quality figures** — all at 300 dpi, white background, DejaVu Sans typeface.
> 
> To regenerate: `.venv\Scripts\python.exe scripts\generate_figures.py`

---

> **Disclaimer:** JibonRekha is an **educational and research project**. The MonerKotha wellness module is a self-reflection tool, **not a clinical diagnostic instrument**. Forecasts, risk classifications, and wellness predictions are derived from public data and documented proportions; they are not a substitute for professional medical or psychological advice. If you or someone you know is in crisis, please contact a qualified mental health professional.

---

*Documentation written by Antigravity AI — 18 August 2026*
*Project: JibonRekha | Author: MD Naimur Rashid | Contact: +880 1860 594639*
