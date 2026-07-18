"""Data loading utilities for JibonRekha.

Default behavior:
  1. Try to fetch real Bangladesh suicide + socioeconomic data from the
     World Bank Open Data API (cached locally for 7 days), then disaggregate
     using documented incidence proportions.
  2. If the network call fails (offline development, API outage), fall back
     to a fully-synthetic dataset that mirrors realistic Bangladesh
     demographic structure so the rest of the pipeline is still demonstrable.

The CSV format on disk is identical in both modes — the
``is_projected`` column is added by the real loader to mark forecast years
the source has not yet published.
"""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from . import config

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Synthetic fallback
# ---------------------------------------------------------------------------
def _generate_synthetic_dataset(
    start_year: int = 2000,
    end_year: int = 2026,
    seed: int = config.RANDOM_SEED,
) -> pd.DataFrame:
    """Synthetic offline-mode generator.

    Used only when the live World Bank fetch fails. The shape and column
    names match the real-data loader so downstream code is unaffected.
    """
    rng = np.random.default_rng(seed)

    rows = []
    base_rate = {
        "Dhaka": 5.8, "Chattogram": 5.2, "Khulna": 7.1, "Rajshahi": 6.4,
        "Barishal": 5.6, "Sylhet": 4.3, "Rangpur": 7.5, "Mymensingh": 6.0,
    }
    age_weight = {
        "0-14": 0.05, "15-24": 0.30, "25-34": 0.25,
        "35-54": 0.22, "55-74": 0.13, "75+": 0.05,
    }
    gender_factor = {"male": 1.15, "female": 0.88}

    division_population = {
        "Dhaka": 44_000_000, "Chattogram": 33_000_000, "Khulna": 17_000_000,
        "Rajshahi": 20_000_000, "Barishal": 9_000_000, "Sylhet": 11_000_000,
        "Rangpur": 18_000_000, "Mymensingh": 12_000_000,
    }

    for year in range(start_year, end_year + 1):
        year_drift = (year - start_year) * 0.03
        gdp = 600 + (year - start_year) * 95 + rng.normal(0, 30)
        unemployment = max(2.0, 5.5 - (year - start_year) * 0.05 + rng.normal(0, 0.4))
        literacy = min(95.0, 50 + (year - start_year) * 1.4 + rng.normal(0, 0.5))

        for division in config.DIVISIONS:
            for gender in config.GENDERS:
                for age in config.AGE_GROUPS:
                    pop_share = age_weight[age]
                    gender_share = 0.51 if gender == "male" else 0.49
                    population = int(
                        division_population[division] * pop_share * gender_share
                    )
                    rate = (
                        base_rate[division]
                        * gender_factor[gender]
                        * (0.5 + 2 * age_weight[age])
                        * (1 + year_drift)
                        + rng.normal(0, 0.6)
                    )
                    rate = max(0.5, rate)
                    suicide_count = int((rate / 100_000) * population)

                    rows.append({
                        "year": year,
                        "division": division,
                        "gender": gender,
                        "age_group": age,
                        "suicide_count": suicide_count,
                        "population": population,
                        "gdp_per_capita": round(gdp, 2),
                        "unemployment_rate": round(unemployment, 2),
                        "literacy_rate": round(literacy, 2),
                        "is_projected": False,
                    })

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Raw loader — real-first, synthetic-fallback
# ---------------------------------------------------------------------------
def load_raw_data(
    *,
    use_real: bool = True,
    force_refresh: bool = False,
    use_synthetic_if_missing: bool = True,
) -> pd.DataFrame:
    """Load the raw dataset.

    Priority:
        1. If a CSV already exists at ``data/raw/bangladesh_suicide_data.csv``
           and it's fresh (or ``use_real=False``), use it as-is.
        2. Otherwise try the World Bank live fetch + disaggregation.
        3. If that fails and ``use_synthetic_if_missing`` is True, fall back
           to the synthetic generator.
    """
    config.ensure_directories()
    raw_path = config.RAW_DATA_DIR / config.RAW_DATASET

    if use_real:
        try:
            from .real_data import build_real_dataset

            df, summary = build_real_dataset(force_refresh=force_refresh)
            logger.info(
                "Loaded real Bangladesh dataset: %d rows, observed %d–%d, projected %s",
                summary.n_rows,
                summary.real_year_range[0],
                summary.real_year_range[1],
                summary.projected_years,
            )
            return df
        except Exception as exc:
            logger.warning("Real data fetch failed (%s); falling back to existing CSV / synthetic.", exc)

    if raw_path.exists():
        return pd.read_csv(raw_path)

    if not use_synthetic_if_missing:
        raise FileNotFoundError(f"Dataset not found at {raw_path}")

    logger.warning("Generating synthetic dataset (offline fallback).")
    df = _generate_synthetic_dataset()
    df.to_csv(raw_path, index=False)
    return df


def load_processed_data(*, force_refresh: bool = False) -> pd.DataFrame:
    """Load the cleaned/processed dataset, building it lazily if absent."""
    from .preprocessing import build_processed_dataset

    processed_path = config.PROCESSED_DATA_DIR / config.PROCESSED_DATASET
    if processed_path.exists() and not force_refresh:
        return pd.read_csv(processed_path)

    return build_processed_dataset(force_refresh=force_refresh)
