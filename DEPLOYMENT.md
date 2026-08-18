# 🚀 JibonRekha — Streamlit Cloud Deployment Guide

Deploy this Streamlit app to **Streamlit Community Cloud** (free) and get a public URL like:
```
https://jibonrekha.streamlit.app
```

---

## What You Need

- GitHub account (free)
- Streamlit Cloud account (free) → https://share.streamlit.io

---

## Step 1 — Push to GitHub

```bash
# If you haven't initialized git yet:
git init
git add .
git commit -m "Initial commit: JibonRekha dashboard"

# Create a new repo on github.com, then:
git remote add origin https://github.com/YOUR_USERNAME/jibonrekha.git
git branch -M main
git push -u origin main
```

> **Files that will NOT be pushed** (listed in `.gitignore`):
> - `.venv/` — local virtual environment
> - `data/raw/*.csv` — cached API data (re-fetched on cloud automatically)
> - `models/*.joblib` — wellness classifier (re-trained on first launch, ~2 sec)
>
> **Files that WILL be pushed:**
> - All `src/`, `app/`, `guide/`, `scripts/` code
> - `reports/figures/*.png` — conference figures
> - `project_document.md`
> - `requirements.txt`, `.streamlit/config.toml`

---

## Step 2 — Connect to Streamlit Cloud

1. Go to **https://share.streamlit.io**
2. Click **"New app"**
3. Fill in the form:

| Field | Value |
|-------|-------|
| Repository | `YOUR_USERNAME/jibonrekha` |
| Branch | `main` |
| Main file path | `app/main.py` |
| App URL (optional) | `jibonrekha` → becomes `jibonrekha.streamlit.app` |

4. Click **"Deploy!"**

---

## Step 3 — Wait (~3–5 minutes)

Streamlit Cloud will:
1. Clone your repo
2. Install dependencies from `requirements.txt`
3. Launch the app

**First run behaviour:**
- World Bank API is called to fetch real Bangladesh data (cached for 7 days on the cloud instance)
- Wellness classifier is trained on first load (~2 seconds)
- Both are cached automatically after that

---

## Step 4 — Share Your Link

Once deployed, you get a permanent public URL:
```
https://YOUR_APPNAME.streamlit.app
```

Add it to your README:
```markdown
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://jibonrekha.streamlit.app)
```

---

## Potential Issues & Fixes

### Issue 1: Prophet / cmdstanpy build fails

**Fix:** Streamlit Cloud uses Ubuntu. Add a `packages.txt` file (already created):
```
# packages.txt — system-level packages for Streamlit Cloud
libgomp1
```

### Issue 2: LSTM memory on free tier

Streamlit Community Cloud free tier has **1 GB RAM**. TensorFlow-CPU + model training may be tight.

**Fix options:**
- Option A: Increase memory by upgrading to Streamlit Cloud Teams ($)
- Option B: Disable LSTM on cloud (auto-fallback to ARIMA already exists in code)
- Option C: Pre-train LSTM weights and commit `.npy` file to repo

### Issue 3: App sleeps after inactivity

Free tier apps **sleep after 7 days of inactivity**.

**Fix:** Keep it active by visiting periodically, or use a free uptime monitor like https://uptimerobot.com

---

## About the Conference Figures

The `reports/figures/` folder contains **22 PNG figures** (300 dpi) that will be visible on GitHub at:
```
https://github.com/YOUR_USERNAME/jibonrekha/tree/main/reports/figures
```

You can embed them directly in GitHub issues, the README, or a GitHub Pages site.

---

## Alternative: Hugging Face Spaces

If Streamlit Cloud has issues with heavy dependencies, try **Hugging Face Spaces** (also free):

1. Go to https://huggingface.co/new-space
2. Select **Streamlit** as SDK
3. Set entry point to `app/main.py`
4. Push your code — same git workflow

HF Spaces has more memory (2–4 GB on free tier) and better handles ML dependencies.

---

## Quick Reference

| Command | What it does |
|---------|-------------|
| `git add . && git commit -m "msg" && git push` | Update cloud app |
| `.venv\Scripts\streamlit run app/main.py` | Run locally |
| `.venv\Scripts\python scripts/generate_figures.py` | Regenerate all 22 figures |

---

*JibonRekha | Author: MD Naimur Rashid*
