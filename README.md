```
     ██╗██╗██████╗  ██████╗ ███╗   ██╗██████╗ ███████╗██╗  ██╗██╗  ██╗ █████╗ 
     ██║██║██╔══██╗██╔═══██╗████╗  ██║██╔══██╗██╔════╝██║ ██╔╝██║  ██║██╔══██╗
     ██║██║██████╔╝██║   ██║██╔██╗ ██║██████╔╝█████╗  █████╔╝ ███████║███████║
██   ██║██║██╔══██╗██║   ██║██║╚██╗██║██╔══██╗██╔══╝  ██╔═██╗ ██╔══██║██╔══██║
╚█████╔╝██║██████╔╝╚██████╔╝██║ ╚████║██║  ██║███████╗██║  ██╗██║  ██║██║  ██║
 ╚════╝ ╚═╝╚═════╝  ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝
       ███████╗██╗   ██╗██╗ ██████╗██╗██████╗ ███████╗   ████████╗██████╗ ███████╗███╗   ██╗██████╗
       ██╔════╝██║   ██║██║██╔════╝██║██╔══██╗██╔════╝   ╚══██╔══╝██╔══██╗██╔════╝████╗  ██║██╔══██╗
       ███████╗██║   ██║██║██║     ██║██║  ██║█████╗        ██║   ██████╔╝█████╗  ██╔██╗ ██║██║  ██║
       ╚════██║██║   ██║██║██║     ██║██║  ██║██╔══╝        ██║   ██╔══██╗██╔══╝  ██║╚██╗██║██║  ██║
       ███████║╚██████╔╝██║╚██████╗██║██████╔╝███████╗      ██║   ██║  ██║███████╗██║ ╚████║██████╔╝
       ╚══════╝ ╚═════╝ ╚═╝ ╚═════╝╚═╝╚═════╝ ╚══════╝      ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═══╝╚═════╝
```

# JibonRekha — Suicide Rate Trend Analysis & Wellness Companion

### *Real-Data Analytics + Bilingual Wellness Check-In for Bangladesh — Powered by Prophet, ARIMA, LSTM, K-Means & a 4-Scale Clinical Scoring Engine*

> **An end-to-end public-health analytics platform built around real WHO and World Bank data.**
> Forecasts national suicide trends through 2031 with Prophet / ARIMA / LSTM, clusters divisions by risk tier, classifies high-risk demographic profiles, and ships an integrated bilingual (Bangla + English) wellness self-reflection tool — **MonerKotha (মনের কথা)** — that maps 18 disguised lifestyle questions to four clinically-validated screening scales (PHQ-9, GAD-7, PSS-4, WHO-5) and returns a friendly state prediction with a built-in crisis safety net.

[![Made by](https://img.shields.io/badge/Made%20by-MD%20Naimur%20Rashid-1F6FA8?style=flat-square)](#-author)
[![Year](https://img.shields.io/badge/Year-2026-1F6FA8?style=flat-square)](#)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](#-license)
[![Live App](https://img.shields.io/badge/Live%20App-jibonrekha.streamlit.app-F4D03F?style=flat-square&logo=streamlit&logoColor=white)](https://jibonrekha.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.10-3776AB?style=flat-square&logo=python&logoColor=white)](#)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.36-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](#)
[![Data](https://img.shields.io/badge/Data-WHO%20%2B%20World%20Bank-2E7D32?style=flat-square)](#-data-source)
[![Wellness%20Classifier](https://img.shields.io/badge/Wellness%20Classifier-99%25%20Synth%20Acc-success?style=flat-square)](#)
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://jibonrekha.streamlit.app)

> 🌐 **Live App:** [https://jibonrekha.streamlit.app](https://jibonrekha.streamlit.app) *(update this URL after deploying to Streamlit Cloud)*

---

## 🎬 Demo Video

[![JibonRekha Demo](https://img.youtube.com/vi/YOUTUBE_VIDEO_ID_HERE/maxresdefault.jpg)](https://youtu.be/YOUTUBE_VIDEO_ID_HERE)

**▶ [Watch Full Demo on YouTube](https://youtu.be/YOUTUBE_VIDEO_ID_HERE)**

> *Replace `YOUTUBE_VIDEO_ID_HERE` with the real video ID once the recording is uploaded.*

---

## 🖼️ Application Hero

![JibonRekha Overview page with national trend and KPIs](guide/screenshots/Overview/01-overview-hero.png)

> *Overview dashboard: data-source banner showing real WHO data (2000–2021) plus projected years, four KPI metric cards, and the national yearly suicide-rate trendline.*

---

## 📸 What You Get

JibonRekha ships with two cohesive sub-products in one Streamlit dashboard. Below is a tour of the major capabilities — every feature runs locally and pulls live data on first launch.

---

### 📊 1. Real-Data Overview Dashboard

The Overview page surfaces the latest year's headline rate, overall change since 2000, peak year, and total record count. Charts use the active theme palette. A provenance banner makes it explicit which years are observed (WHO/World Bank) versus linearly projected.

<div align="center">
  <img src="guide/screenshots/Overview/01-overview-hero.png" width="48%">
  <img src="guide/screenshots/Overview/02-overview-national-trend.png" width="48%">
</div>
<div align="center">
  <img src="guide/screenshots/Overview/03-overview-top-divisions.png" width="48%">
  <img src="guide/screenshots/Overview/04-overview-raw-data.png" width="48%">
</div>

---

### 📈 2. Trend Analysis with Gender / Age / Division Splits

Four tabs slice the data by Gender, Age groups, Divisions, and Year-over-Year change. Heatmaps reveal age-group × year patterns; bar charts highlight the most-affected divisions in any chosen year window.

<div align="center">
  <img src="guide/screenshots/Trend_Analysis/01-trend-analysis-1.png" width="48%">
  <img src="guide/screenshots/Trend_Analysis/02-trend-analysis-2.png" width="48%">
</div>
<div align="center">
  <img src="guide/screenshots/Trend_Analysis/03-trend-analysis-3.png" width="48%">
  <img src="guide/screenshots/Trend_Analysis/04-trend-analysis-4.png" width="48%">
</div>
<div align="center">
  <img src="guide/screenshots/Trend_Analysis/05-trend-analysis-5.png" width="48%">
</div>

---

### 🔮 3. Forecasting — Prophet / ARIMA / LSTM

Pick a model, set a 1–10 year horizon, and run. Each forecast returns a trend label (increasing / decreasing / stable), an interactive history-vs-forecast line chart with a confidence band, and a CSV export button. The LSTM backbone uses GPU-friendly TensorFlow with iterative sequence prediction.

<!-- Add forecast screenshots here once available -->

---

### 🌀 4. K-Means Risk Clustering

Standardised features (avg & max suicide rate, unemployment, GDP, literacy) feed K-Means with `k=3`. Clusters are post-mapped to Low / Medium / High risk tiers based on average rate, displayed as colored pills next to each division plus a centroid table for inspection.

<div align="center">
  <img src="guide/screenshots/Risk_Clustering/01-risk-clustering-1.png" width="48%">
  <img src="guide/screenshots/Risk_Clustering/02-risk-clustering-2.png" width="48%">
</div>
<div align="center">
  <img src="guide/screenshots/Risk_Clustering/03-risk-clustering-3.png" width="48%">
</div>

---

### 🎯 5. Random Forest Risk Classifier

A Random Forest trained on tertile-binned suicide rates predicts the risk level for any hypothetical scenario the user fills in. Feature importance plotted live; class probabilities shown as a horizontal bar with theme-aware colors.

<div align="center">
  <img src="guide/screenshots/Risk_Classifier/01-risk-classifier-1.png" width="48%">
  <img src="guide/screenshots/Risk_Classifier/02-risk-classifier-2.png" width="48%">
</div>
<div align="center">
  <img src="guide/screenshots/Risk_Classifier/03-risk-classifier-3.png" width="48%">
  <img src="guide/screenshots/Risk_Classifier/04-risk-classifier-4.png" width="48%">
</div>

---

### 🪷 6. MonerKotha (মনের কথা) — Bilingual Wellness Check-In

A 3-minute wellness self-reflection in Bangla + English. 18 lifestyle-styled questions map to PHQ-9 + GAD-7 + PSS-4 + WHO-5. Features a clinical scoring engine, radar charts, session history, and an in-quiz crisis safety card that appears if risk is detected.

<div align="center">
  <img src="guide/screenshots/Wellness-Check-In/01-wellness-checkin-1.png" width="48%">
  <img src="guide/screenshots/Wellness-Check-In/02-wellness-checkin-2.png" width="48%">
</div>
<div align="center">
  <img src="guide/screenshots/Wellness-Check-In/03-wellness-checkin-3.png" width="48%">
  <img src="guide/screenshots/Wellness-Check-In/04-wellness-checkin-4.png" width="48%">
</div>
<div align="center">
  <img src="guide/screenshots/Wellness-Check-In/05-wellness-checkin-5.png" width="48%">
  <img src="guide/screenshots/Wellness-Check-In/06-wellness-checkin-6.png" width="48%">
</div>

---

## ✨ Features

| Feature | Description |
|---|---|
| 🌐 **Real Live Data** | Pulls WHO/World Bank suicide + socioeconomic indicators on first launch (cached 7 days, falls back to clearly-labeled synthetic if offline) |
| 📈 **Three Forecasting Models** | Prophet (default, robust), ARIMA (statistical baseline), LSTM (TensorFlow, GPU-aware) — switchable in UI with horizon slider |
| 🌀 **Risk Clustering** | K-Means on standardised socioeconomic + rate features, post-mapped to Low / Medium / High tiers |
| 🎯 **Risk Classifier** | Random Forest with class-balanced weights + feature-importance plot + scenario-based prediction form |
| 🪷 **Bilingual Wellness Check-In** | 18 disguised questions mapped to PHQ-9 + GAD-7 + PSS-4 + WHO-5; bilingual UI with app-level **and** per-question locale toggles |
| 🩺 **Clinical Scoring Engine** | Mean-imputation for skipped items, low-confidence flag at >30% skip, reverse-scoring for positive items, cutoff-based bands per scale |
| 🤖 **Wellness State Classifier** | Random Forest trained on 2 500 stratified synthetic samples derived from clinical cutoff bands; ~99% on the synthetic test split |
| 🛟 **Crisis Safety Net** | In-quiz crisis card when PHQ-9 Q9 > 0; Submit gated until acknowledged; results-page card on PHQ-9 ≥ 20 / GAD-7 ≥ 15 / Needs Support proba ≥ 0.6 |
| 💬 **Locale-Aware Insights** | Template-based 2–3 sentence reflection in the user's locale, picking up to 2 weakest of 6 wellness axes plus a state-appropriate closer |
| 📥 **Session History + CSV** | Per-result CSV download, full-history CSV download/upload, soft 7-day cool-down warning |
| 🌗 **Theme Engine** | Sky (Light) + Aurum (Dark) with theme-aware Plotly palettes and exhaustive CSS coverage of Streamlit primitives |
| 🌐 **Bilingual Sidebar Nav** | EN / বাং toggle in the sidebar; all navigation labels and major UI strings localised through a central translation registry |
| 🚀 **One-Click Run** | F5 in VS Code, `Ctrl+Shift+B` task, `run.bat`, or `run.ps1` — pick whichever is comfortable |
| 🔒 **Privacy by Design** | Wellness answers stay in `st.session_state`; nothing is transmitted off-device |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Dashboard** | Streamlit 1.36 · Plotly 5.22 · streamlit-option-menu |
| **Core Stack** | Python 3.10 · NumPy 1.26 · Pandas 2.2 · SciPy 1.13 |
| **Classical ML** | scikit-learn 1.5 (RandomForest, KMeans, StandardScaler) · XGBoost 2.0 |
| **Forecasting** | Prophet 1.1 + cmdstanpy · statsmodels (ARIMA) · TensorFlow 2.16 (LSTM) |
| **Explainability** | SHAP 0.45 |
| **Real Data Source** | World Bank Open Data API · WHO Global Health Observatory |
| **Persistence** | Joblib 1.4 (model artifacts) · Streamlit caching · CSV (data) |
| **Wellness Engine** | Custom 18-question registry · 4-scale scoring engine · RandomForest state classifier |
| **Theme & i18n** | Hand-written CSS injection · bilingual translation registry (EN + BN) |
| **Hardware Tested** | Windows 11 · Python 3.10 venv · CPU-friendly (LSTM auto-falls back to ARIMA on tiny series) |

---

## 📁 Project Structure

```
jibonrekha/
│
├── README.md                      # This file
├── requirements.txt               # Python dependencies
├── run.bat / run.ps1              # One-click launchers (outside VS Code)
├── .vscode/                       # F5 launch config + tasks + interpreter pin
├── .streamlit/config.toml         # Streamlit base theme (matches Sky)
│
├── 📁 data/
│   ├── 📁 raw/                    # World Bank fetch + cache meta
│   └── 📁 processed/              # Cleaned + feature-engineered CSV
│
├── 📁 models/                     # Trained artifacts (gitignored once large)
│   └── wellness_classifier.joblib # RandomForest wellness state classifier
│
├── 📁 src/
│   ├── config.py                  # Paths, constants, themes, palettes
│   ├── real_data.py               # World Bank fetcher + disaggregation
│   ├── data_loader.py             # Real-first / synthetic-fallback loader
│   ├── preprocessing.py           # Cleaning, feature engineering, aggregation
│   ├── eda.py                     # Reusable data-summary helpers
│   ├── 📁 models/
│   │   ├── forecasting.py         # Prophet / ARIMA / LSTM
│   │   ├── clustering.py          # K-Means risk tiers
│   │   └── classifier.py          # Demographic risk classifier
│   └── 📁 wellness/
│       ├── i18n.py                # Bilingual translation registry
│       ├── questions.py           # 18 disguised questions + scale mapping
│       ├── scales.py              # PHQ-9 / GAD-7 / PSS-4 / WHO-5 scoring
│       ├── classifier.py          # Wellness state classifier
│       └── insights.py            # Locale-aware insight templates
│
├── 📁 app/
│   ├── main.py                    # Streamlit entry point
│   ├── 📁 theme/                  # Theme engine + state badge helper
│   ├── 📁 components/
│   │   ├── charts.py              # Generic themed Plotly helpers
│   │   └── wellness_charts.py     # Gauge, radar, state-proba bar, history
│   └── 📁 views/                  # All page renderers (renamed from `pages/` so Streamlit doesn't auto-mount)
│       ├── page_overview.py
│       ├── page_trends.py
│       ├── page_forecast.py
│       ├── page_clustering.py
│       ├── page_classifier.py
│       └── page_wellness.py       # Landing → quiz → results state machine
│
├── 📁 scripts/
│   └── smoke_test.py              # Full-pipeline non-UI sanity check
│
├── 📁 notebooks/
│   └── 01_eda.ipynb               # Original exploration
│
├── 📁 reports/                    # Generated insight exports
└── 📁 guide/                      # User manual + screenshot guide + voiceover script
    ├── instruction.md             # End-user manual
    ├── screenshot_guide.md        # What to capture and what to name each file
    ├── voiceover_script.md        # Bangla + English narration for the demo video
    └── 📁 screenshots/            # Drop captured PNGs here using the names in screenshot_guide.md
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10** (tested) — newer versions usually fine, but Prophet's wheels are happiest on 3.10
- **Internet access on first run** — pulls real data from the World Bank API (cached 7 days locally)
- A web browser (Chrome / Edge / Firefox)

### 1. Clone the repository

```bash
git clone https://github.com/<your-handle>/jibonrekha.git
cd jibonrekha
```

### 2. Create a virtual environment

```powershell
# Windows PowerShell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
python3.10 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app — pick your style

| You want | Do this |
|---|---|
| **F5 in VS Code with debugger** | Open the folder in VS Code → press `F5` → pick *Streamlit: JibonRekha* |
| **VS Code task (no debugger)** | `Ctrl+Shift+B` → *Run Streamlit* |
| **Double-click outside VS Code** | `run.bat` (Windows) |
| **PowerShell** | `./run.ps1` |
| **Plain CLI** | `streamlit run app/main.py` |

The dashboard opens at **http://localhost:8501** — it will auto-refresh on file changes.

The first launch fetches the real Bangladesh data (a few seconds) and trains the wellness classifier (~2 s) — both are cached afterward.

---

## ⚙️ How It Works

```
User opens dashboard
        ↓
Sidebar — pick language (EN / বাং), theme (Sky / Aurum), and page
        ↓
┌────────────────────────────────────────────────────────┐
│  Real-Data Pipeline (analytics pages)                  │
│  ────────────────────────────────────────────────────  │
│  World Bank API ──► country-level series cached locally│
│         ↓                                              │
│  Disaggregator ──► (year × division × gender × age)    │
│  using documented Bangladesh study proportions          │
│         ↓                                              │
│  preprocessing.py ──► clean + suicide_rate per 100k    │
│         ↓                                              │
│  Overview · Trends · Forecast · Clustering · Classifier│
└────────────────────────────────────────────────────────┘
        ↓
┌────────────────────────────────────────────────────────┐
│  MonerKotha — Wellness Check-In                        │
│  ────────────────────────────────────────────────────  │
│  Landing ──► Quiz (18 Q) ──► Scoring engine            │
│                                  ↓                     │
│   PHQ-9 · GAD-7 · PSS-4 · WHO-5 ──► 6-axis radar       │
│                                  ↓                     │
│  Wellness state classifier ──► state + probabilities   │
│                                  ↓                     │
│  Insight templates (locale-aware)                       │
│                                  ↓                     │
│  Crisis triggers ──► safety card if any threshold hit  │
│                                  ↓                     │
│  Results page + CSV export + session history           │
└────────────────────────────────────────────────────────┘
```

---

## 📊 Data Source

JibonRekha pulls **real Bangladesh data** at startup from the [World Bank Open Data API](https://data.worldbank.org/) (no auth, public-domain license), specifically:

| Indicator | Code | Coverage |
|---|---|---|
| Suicide mortality rate, total | `SH.STA.SUIC.P5` | 2000–2021 (WHO GHO) |
| Suicide mortality rate, male | `SH.STA.SUIC.MA.P5` | 2000–2021 |
| Suicide mortality rate, female | `SH.STA.SUIC.FE.P5` | 2000–2021 |
| GDP per capita (current USD) | `NY.GDP.PCAP.CD` | 1960–2024 |
| Unemployment rate (modeled ILO) | `SL.UEM.TOTL.ZS` | 1991–2025 |
| Adult literacy rate | `SE.ADT.LITR.ZS` | 1981–2022 (sparse, interpolated) |
| Total population | `SP.POP.TOTL` | 1960– |

The fetched data is cached at `data/raw/bangladesh_suicide_data.csv` and refreshed weekly. WHO's most recent published cycle covers **2000–2021**; later years (**2022–2026**) are linearly projected from the 5-year trend and flagged via `is_projected=True`, with a banner shown on the Overview page.

WHO/World Bank do not publish division- or age-group-level suicide data for Bangladesh. The dashboard therefore distributes the national totals onto the (year × division × gender × age) schema using **fixed proportions documented in peer-reviewed studies**:

- Mashreky et al. (2013) — division-level rural surveillance weights
- Khan et al. (2017) — age-group incidence distribution
- Arafat & Khan (2021) — gender-share confirmation

These proportions are constants (no random sampling), so the numbers stay reproducible and the population-weighted aggregate rebuilds the World Bank national figure to within rounding (e.g., 2021: ours 2.840 vs WB 2.81).

If the network call fails (offline development, API outage), the loader falls back to a clearly-labeled synthetic generator so the rest of the pipeline still runs.

---

## 📈 Results

| Component | Metric | Value |
|---|---|---|
| Real-data round-trip | 2017–2021 aggregated rate vs WB published | **±0.03 per 100k** |
| Risk clustering (divisions) | Khulna / Rangpur identified as highest-risk | matches Mashreky 2013 ✅ |
| Demographic Risk Classifier (RandomForest) | Test accuracy | **0.967** |
| Wellness State Classifier (RandomForest) | Synthetic-test accuracy | **0.99** |
| Forecast (Prophet, 5y) | Trend label | decreasing — consistent with WHO downtrend |

Per-scale band coverage in the wellness scoring is fully exercised in `scripts/smoke_test.py`.

---

## 🪷 About MonerKotha (মনের কথা)

The wellness check-in is the most sensitive part of this project. Design choices worth flagging:

- **Disguised vs direct items** — 17 of the 18 questions are reframed as lifestyle reflections so the user does not feel clinically tested. The single direct item (PHQ-9 Q9, suicidal ideation) is asked with empathetic phrasing because indirection there would be unsafe.
- **Reverse scoring** — Positive-direction items (cheerful, calm, in control) are reverse-scored so they map onto the underlying clinical scales correctly.
- **Skip handling** — Skipped items use mean-imputation within the same scale, and a `low_confidence` flag fires if more than 30% of items in any scale are skipped.
- **Crisis triggers** — Combined: PHQ-9 Q9 > 0 (in-quiz) **or** PHQ-9 ≥ 20 **or** GAD-7 ≥ 15 **or** Needs-Support probability ≥ 0.6 (results page).
- **Privacy** — Nothing leaves the browser. No telemetry, no LLM calls, no network for the wellness path at all (the analytics path is the only network user, on first launch).

---

## 📦 requirements.txt (excerpt)

```txt
# Core
numpy==1.26.4
pandas==2.2.2
scipy==1.13.1

# Visualization
plotly==5.22.0
matplotlib==3.9.0

# ML / Stats
scikit-learn==1.5.0
statsmodels==0.14.2
prophet==1.1.5
xgboost==2.0.3

# Deep Learning
tensorflow==2.16.1

# Explainability
shap==0.45.1

# Dashboard
streamlit==1.36.0
streamlit-option-menu==0.3.13

# Utilities
joblib==1.4.2
openpyxl==3.1.5
tqdm==4.66.4
```

> Full pinned list lives in `requirements.txt`.

---

## 🤝 Contributing

1. Fork the repo
2. Create your feature branch: `git checkout -b feature/AmazingFeature`
3. Commit your changes: `git commit -m 'Add AmazingFeature'`
4. Push: `git push origin feature/AmazingFeature`
5. Open a Pull Request

Please run `python scripts/smoke_test.py` before sending a PR.

---

## 📄 License

Licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

- **WHO Global Health Observatory** — primary suicide-rate data
- **World Bank Open Data** — public-domain API + supporting socioeconomic indicators
- **Mashreky et al. (2013)**, **Khan et al. (2017)**, **Arafat & Khan (2021)** — Bangladesh-specific epidemiology references for division & age disaggregation
- **PHQ-9, GAD-7, PSS-4, WHO-5** — clinically-validated screening scales used in the wellness module
- **Streamlit, Prophet, scikit-learn, TensorFlow, Plotly** — open-source foundations

---

## 👨‍💻 Author

**MD Naimur Rashid**

📞 +880 1860 594639
🌐 [naimurrashid.dev](https://naimurrashid.dev/) | 📝 [Blog](https://blog.naimurrashid.dev/) | 💡 [TIL](https://til.naimurrashid.dev/)

[![GitHub](https://img.shields.io/badge/GitHub-naimurrashid-181717?style=for-the-badge&logo=github)](https://github.com/naimurhamim)

---

## ⚠️ Disclaimer

JibonRekha is an **educational and research project**. The MonerKotha wellness module is a **reflection tool, not a clinical diagnostic instrument**. Predictions, forecasts and risk classifications are derived from publicly-available data and documented proportions; they are **not a substitute for professional medical, psychological, or epidemiological advice**.

If you or someone you know is in crisis, please reach out:

- **MD Naimur Rashid** — +880 1860 594639

Always consult a qualified mental-health professional for clinical decisions.

---



⭐ **If JibonRekha helped your project, please give it a star!** ⭐
