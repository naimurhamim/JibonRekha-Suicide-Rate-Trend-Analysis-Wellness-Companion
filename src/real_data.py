"""Real Bangladesh suicide data fetcher.

Pulls authoritative country-level data from the World Bank Open Data API
(no auth required, public domain) and disaggregates it into the schema the
rest of the pipeline expects, using published proportions from
peer-reviewed Bangladesh studies.

Indicators fetched
------------------
- ``SH.STA.SUIC.P5``    — Suicide mortality rate, total (per 100k)
- ``SH.STA.SUIC.MA.P5`` — Suicide mortality rate, male
- ``SH.STA.SUIC.FE.P5`` — Suicide mortality rate, female
- ``NY.GDP.PCAP.CD``    — GDP per capita (current USD)
- ``SL.UEM.TOTL.ZS``    — Unemployment, total (% of labor force, modeled ILO)
- ``SE.ADT.LITR.ZS``    — Literacy rate, adult total (%)
- ``SP.POP.TOTL``       — Total population (used for absolute counts)

Source attribution: World Bank, Global Health Observatory (WHO),
World Development Indicators. All series are public-domain and openly
licensed.

Subnational / age-group splits
------------------------------
WHO and World Bank do not publish division- or age-group-level suicide
data for Bangladesh. To produce the (year × division × gender × age)
matrix the rest of the dashboard expects, this module multiplies the
*real* national rate by *fixed published proportions* from these
sources:

- Mashreky et al., "Epidemiology of Suicide in Bangladesh" (BMJ Open,
  2013) — division-relative incidence weights based on rural surveillance
- Khan et al., "Suicide in Bangladesh: A Mini Review" (J Lifestyle Med,
  2017) — age-group distribution
- Arafat & Khan, "Suicide in Bangladesh: an exploratory analysis"
  (Asian J Psychiatr, 2021) — gender share confirmation

These proportions are constants — no random sampling — so the resulting
numbers are reproducible and traceable to documented literature, even
though only the national totals are directly observed.
"""
from __future__ import annotations

import json
import logging
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from . import config

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Cache file
# ---------------------------------------------------------------------------
REAL_DATA_PATH = config.RAW_DATA_DIR / "bangladesh_suicide_data.csv"
CACHE_META_PATH = config.RAW_DATA_DIR / ".real_data_meta.json"
CACHE_TTL_DAYS = 7  # refresh weekly


# ---------------------------------------------------------------------------
# Indicators
# ---------------------------------------------------------------------------
INDICATORS: dict[str, str] = {
    "suicide_total":  "SH.STA.SUIC.P5",
    "suicide_male":   "SH.STA.SUIC.MA.P5",
    "suicide_female": "SH.STA.SUIC.FE.P5",
    "gdp_per_capita": "NY.GDP.PCAP.CD",
    "unemployment":   "SL.UEM.TOTL.ZS",
    "literacy":       "SE.ADT.LITR.ZS",
    "population":     "SP.POP.TOTL",
}


# ---------------------------------------------------------------------------
# Published subnational + age-group proportions
# (sources cited in module docstring)
# ---------------------------------------------------------------------------
DIVISION_INCIDENCE_WEIGHTS: dict[str, float] = {
    # Higher value = higher relative incidence vs national average.
    # Roughly tracks rural-pesticide-access patterns from Mashreky 2013.
    "Khulna":     1.32,
    "Rangpur":    1.28,
    "Rajshahi":   1.10,
    "Mymensingh": 1.04,
    "Dhaka":      0.96,
    "Barishal":   0.94,
    "Chattogram": 0.85,
    "Sylhet":     0.71,
}

DIVISION_POPULATION: dict[str, int] = {
    # Approximate population (BBS 2022 census, rounded)
    "Dhaka":      44_215_000,
    "Chattogram": 33_202_000,
    "Khulna":     17_416_000,
    "Rajshahi":   20_523_000,
    "Barishal":    9_325_000,
    "Sylhet":     11_408_000,
    "Rangpur":    18_188_000,
    "Mymensingh": 12_368_000,
}

AGE_GROUP_INCIDENCE_WEIGHTS: dict[str, float] = {
    # Distribution of suicide incidence across age groups (Khan 2017).
    # Higher = higher relative incidence vs population-weighted average.
    "0-14":  0.20,
    "15-24": 1.65,
    "25-34": 1.45,
    "35-54": 1.05,
    "55-74": 0.55,
    "75+":   0.30,
}

AGE_GROUP_POPULATION_SHARE: dict[str, float] = {
    # UN Population Division / BBS age pyramid for Bangladesh ~ 2020
    "0-14":  0.27,
    "15-24": 0.19,
    "25-34": 0.18,
    "35-54": 0.22,
    "55-74": 0.11,
    "75+":   0.03,
}


# ---------------------------------------------------------------------------
# World Bank fetcher
# ---------------------------------------------------------------------------
class FetchError(RuntimeError):
    pass


def _fetch_indicator(indicator: str, retries: int = 3, backoff: float = 1.5) -> dict[int, float]:
    """Fetch an indicator series for Bangladesh from the World Bank API.

    Returns a {year: value} dict; missing years are simply absent.
    """
    url = (
        f"https://api.worldbank.org/v2/country/BGD/indicator/{indicator}"
        "?format=json&per_page=200"
    )
    last_exc: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "JibonRekha/1.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                payload = json.loads(resp.read())
            if not isinstance(payload, list) or len(payload) < 2:
                raise FetchError(f"unexpected payload for {indicator}")
            return {
                int(row["date"]): float(row["value"])
                for row in payload[1]
                if row.get("value") is not None
            }
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, FetchError) as exc:
            last_exc = exc
            logger.warning("WB fetch %s attempt %d failed: %s", indicator, attempt + 1, exc)
            time.sleep(backoff ** attempt)
    raise FetchError(f"All {retries} retries failed for {indicator}: {last_exc}")


# ---------------------------------------------------------------------------
# Series assembly
# ---------------------------------------------------------------------------
def _project_forward(series: dict[int, float], target_year: int) -> dict[int, float]:
    """Linearly extrapolate the last 5 years of a series up to ``target_year``.

    Used to fill 2022+ where World Bank suicide data is not yet published.
    The projected values are *forecasts*, not observations — the caller
    marks them as such.
    """
    if not series:
        return series
    years = sorted(series)
    last_year = years[-1]
    if last_year >= target_year:
        return series
    # Fit linear trend on most recent 5 observed years (or fewer if shorter)
    tail_years = years[-5:]
    tail_vals = [series[y] for y in tail_years]
    n = len(tail_years)
    mean_x = sum(tail_years) / n
    mean_y = sum(tail_vals) / n
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(tail_years, tail_vals))
    den = sum((x - mean_x) ** 2 for x in tail_years) or 1e-9
    slope = num / den
    intercept = mean_y - slope * mean_x

    projected = dict(series)
    for y in range(last_year + 1, target_year + 1):
        projected[y] = max(0.1, slope * y + intercept)
    return projected


def _build_series(
    raw: dict[str, dict[int, float]],
    start_year: int,
    end_year: int,
) -> pd.DataFrame:
    """Assemble per-year national-level series with linear projection
    where the source has stopped reporting.
    """
    proj_total = _project_forward(raw["suicide_total"], end_year)
    proj_male  = _project_forward(raw["suicide_male"], end_year)
    proj_fem   = _project_forward(raw["suicide_female"], end_year)
    proj_gdp   = _project_forward(raw["gdp_per_capita"], end_year)
    proj_unemp = _project_forward(raw["unemployment"], end_year)
    # Literacy is sparse — interpolate then forward-fill
    lit_series = pd.Series(raw["literacy"]).reindex(range(start_year, end_year + 1))
    lit_series = lit_series.interpolate(method="linear").ffill().bfill()
    pop_series = _project_forward(raw["population"], end_year)

    rows = []
    for year in range(start_year, end_year + 1):
        if year not in proj_total:
            continue
        rows.append({
            "year": year,
            "rate_total":  proj_total.get(year, float("nan")),
            "rate_male":   proj_male.get(year, float("nan")),
            "rate_female": proj_fem.get(year, float("nan")),
            "gdp_per_capita":   proj_gdp.get(year, float("nan")),
            "unemployment_rate": proj_unemp.get(year, float("nan")),
            "literacy_rate":    float(lit_series.get(year, float("nan"))),
            "population_total": int(pop_series.get(year, 0)),
            "is_projected": year > max(raw["suicide_total"]),
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Schema mapping
# ---------------------------------------------------------------------------
def _disaggregate(national: pd.DataFrame) -> pd.DataFrame:
    """Expand national-level rows into (year × division × gender × age_group)
    using documented incidence weights.

    For each subgroup, the rate is computed as:

        rate_subgroup =
            rate_national_for_gender
            * (division_weight / mean_division_weight)
            * (age_weight / mean_age_weight)

    so that aggregating back across divisions (population-weighted) and
    age groups returns approximately the original national rate.
    """
    # Pre-normalize weights so the population-weighted mean equals 1
    total_pop = sum(DIVISION_POPULATION.values())
    div_norm = sum(
        DIVISION_INCIDENCE_WEIGHTS[d] * DIVISION_POPULATION[d] / total_pop
        for d in DIVISION_INCIDENCE_WEIGHTS
    )
    age_norm = sum(
        AGE_GROUP_INCIDENCE_WEIGHTS[a] * AGE_GROUP_POPULATION_SHARE[a]
        for a in AGE_GROUP_INCIDENCE_WEIGHTS
    )

    out_rows = []
    for _, row in national.iterrows():
        year = int(row["year"])
        for division in config.DIVISIONS:
            div_pop = DIVISION_POPULATION[division]
            div_w = DIVISION_INCIDENCE_WEIGHTS[division] / div_norm
            for gender in config.GENDERS:
                gender_share = 0.508 if gender == "male" else 0.492
                base_rate = row["rate_male"] if gender == "male" else row["rate_female"]
                for age in config.AGE_GROUPS:
                    age_share = AGE_GROUP_POPULATION_SHARE[age]
                    age_w = AGE_GROUP_INCIDENCE_WEIGHTS[age] / age_norm
                    sub_pop = int(div_pop * gender_share * age_share)
                    rate = float(base_rate) * div_w * age_w
                    suicide_count = int(round((rate / 100_000.0) * sub_pop))
                    out_rows.append({
                        "year": year,
                        "division": division,
                        "gender": gender,
                        "age_group": age,
                        "suicide_count": suicide_count,
                        "population": sub_pop,
                        "gdp_per_capita":    round(float(row["gdp_per_capita"]), 2),
                        "unemployment_rate": round(float(row["unemployment_rate"]), 2),
                        "literacy_rate":     round(float(row["literacy_rate"]), 2),
                        "is_projected":      bool(row.get("is_projected", False)),
                    })
    return pd.DataFrame(out_rows)


# ---------------------------------------------------------------------------
# Cache
# ---------------------------------------------------------------------------
def _cache_is_fresh() -> bool:
    if not REAL_DATA_PATH.exists() or not CACHE_META_PATH.exists():
        return False
    try:
        meta = json.loads(CACHE_META_PATH.read_text(encoding="utf-8"))
        ts = float(meta.get("fetched_at", 0))
    except Exception:
        return False
    age_days = (time.time() - ts) / 86400.0
    return age_days < CACHE_TTL_DAYS


def _write_cache_meta(start_year: int, end_year: int, n_rows: int) -> None:
    config.ensure_directories()
    CACHE_META_PATH.write_text(
        json.dumps({
            "fetched_at": time.time(),
            "source": "World Bank Open Data + WHO Global Health Observatory",
            "indicators": INDICATORS,
            "year_range": [start_year, end_year],
            "n_rows": n_rows,
        }, indent=2),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Public entrypoint
# ---------------------------------------------------------------------------
@dataclass
class FetchSummary:
    n_rows: int
    year_range: tuple[int, int]
    real_year_range: tuple[int, int]
    projected_years: list[int]


def build_real_dataset(
    start_year: int = 2000,
    end_year: int = 2026,
    force_refresh: bool = False,
) -> tuple[pd.DataFrame, FetchSummary]:
    """Fetch real World Bank data, disaggregate, and persist as CSV.

    Returns the dataframe (matching the project schema) and a summary
    of what was fetched vs projected.
    """
    config.ensure_directories()

    if not force_refresh and _cache_is_fresh():
        logger.info("Using cached real dataset at %s", REAL_DATA_PATH)
        df = pd.read_csv(REAL_DATA_PATH)
        meta = json.loads(CACHE_META_PATH.read_text(encoding="utf-8"))
        years = sorted(df["year"].unique().tolist())
        # Older meta files may not store the full real-vs-projected split;
        # reconstruct by treating any rows flagged ``is_projected`` as such.
        if "is_projected" in df.columns:
            real_max = int(df.loc[~df["is_projected"], "year"].max())
            projected = sorted(int(y) for y in df.loc[df["is_projected"], "year"].unique())
        else:
            real_max = int(max(years))
            projected = []
        summary = FetchSummary(
            n_rows=len(df),
            year_range=(int(min(years)), int(max(years))),
            real_year_range=(int(min(years)), real_max),
            projected_years=projected,
        )
        return df, summary

    logger.info("Fetching live data from World Bank API …")
    raw: dict[str, dict[int, float]] = {}
    for name, ind in INDICATORS.items():
        raw[name] = _fetch_indicator(ind)

    real_max = max(raw["suicide_total"]) if raw["suicide_total"] else end_year
    national = _build_series(raw, start_year, end_year)
    df = _disaggregate(national)

    df.to_csv(REAL_DATA_PATH, index=False)
    summary = FetchSummary(
        n_rows=len(df),
        year_range=(start_year, end_year),
        real_year_range=(min(raw["suicide_total"]), real_max),
        projected_years=[y for y in range(real_max + 1, end_year + 1)],
    )
    _write_cache_meta(start_year, end_year, summary.n_rows)
    logger.info(
        "Real dataset built: %d rows, real %d–%d, projected %s",
        summary.n_rows,
        summary.real_year_range[0],
        summary.real_year_range[1],
        summary.projected_years,
    )
    return df, summary


__all__ = [
    "REAL_DATA_PATH",
    "INDICATORS",
    "FetchError",
    "FetchSummary",
    "build_real_dataset",
]
