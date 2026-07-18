"""Wellness state classifier.

Trains a Random Forest on synthetically-generated PHQ-9/GAD-7/PSS-4/WHO-5
score combinations and labels them into one of four user-friendly states:
    - Thriving
    - Coping Well
    - Feeling the Strain
    - Needs Support

The classifier is persisted to `models/wellness_classifier.joblib` and
reused on subsequent runs.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

from .. import config
from .scales import FEATURE_NAMES, ScoringResult, feature_vector


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
WELLNESS_STATES: tuple[str, ...] = (
    "Thriving",
    "Coping Well",
    "Feeling the Strain",
    "Needs Support",
)

STATE_TO_I18N: dict[str, str] = {
    "Thriving": "state.thriving",
    "Coping Well": "state.coping_well",
    "Feeling the Strain": "state.feeling_strain",
    "Needs Support": "state.needs_support",
}

LOW_CONFIDENCE_THRESHOLD = 0.5
N_SYNTHETIC_SAMPLES = 2500
MODEL_PATH = config.MODELS_DIR / "wellness_classifier.joblib"


# ---------------------------------------------------------------------------
# Result dataclasses
# ---------------------------------------------------------------------------
@dataclass
class ClassifierBundle:
    """Trained model + metadata, persisted to disk."""
    model: RandomForestClassifier
    feature_names: list[str]
    classes: list[str]
    accuracy: float


@dataclass
class WellnessPrediction:
    state: str                         # english label, e.g., "Coping Well"
    state_i18n_key: str                # i18n key, e.g., "state.coping_well"
    probabilities: dict[str, float]    # state -> probability
    confidence: float                  # top probability
    is_uncertain: bool                 # confidence < LOW_CONFIDENCE_THRESHOLD


# ---------------------------------------------------------------------------
# Synthetic data generator
# ---------------------------------------------------------------------------
def _label_from_scores(
    phq9: float, gad7: float, pss4: float, who5_pct: float,
) -> str:
    """Deterministically label a (synthetic) sample using clinical cutoffs."""
    # Most severe overrides everything
    if phq9 >= 15 or gad7 >= 15:
        return "Needs Support"
    if phq9 >= 10 or gad7 >= 10 or pss4 >= 11:
        return "Feeling the Strain"
    if phq9 <= 4 and gad7 <= 4 and pss4 <= 5 and who5_pct >= 60:
        return "Thriving"
    return "Coping Well"


def _axes_from_scores(
    phq9: float, gad7: float, pss4: float, who5_pct: float,
    rng: np.random.Generator,
) -> tuple[float, float, float, float, float, float]:
    """Approximate radar-axis values from scale scores plus small noise.

    Each axis is in 0-100 (higher = better) and broadly tracks the scales
    that dominate it.
    """
    noise = lambda: float(rng.normal(0, 5))
    mood = max(0.0, min(100.0, 100.0 - (phq9 / 27.0 * 100.0) + noise()))
    anxiety = max(0.0, min(100.0, 100.0 - (gad7 / 21.0 * 100.0) + noise()))
    stress = max(0.0, min(100.0, 100.0 - (pss4 / 16.0 * 100.0) + noise()))
    # Sleep / energy correlate with PHQ-9 (somatic items)
    sleep = max(0.0, min(100.0, 100.0 - (phq9 / 27.0 * 90.0) + noise()))
    energy = max(0.0, min(100.0, 100.0 - (phq9 / 27.0 * 95.0) + noise()))
    # Social correlates with WHO-5 (and inversely with GAD-7 irritability/PSS overwhelm)
    social = max(0.0, min(100.0, 0.6 * who5_pct + 0.4 * (100.0 - gad7 / 21.0 * 100.0) + noise()))
    return mood, anxiety, stress, sleep, social, energy


def generate_synthetic_dataset(
    n_samples: int = N_SYNTHETIC_SAMPLES,
    seed: int = config.RANDOM_SEED,
) -> pd.DataFrame:
    """Generate a balanced synthetic training set across all four scales.

    Sampling strategy: stratified random across the scale ranges so all
    bands are represented, with ~equal coverage of best/mid/worst.
    """
    rng = np.random.default_rng(seed)

    # 4 strata roughly aligned with target classes — over-sample harder cases
    # so the classifier sees enough variety in the "Needs Support" region too.
    strata_specs = [
        # (n, phq9_range, gad7_range, pss4_range, who5_range)
        (int(n_samples * 0.30), (0, 5),   (0, 5),   (0, 5),   (60, 100)),  # thriving-ish
        (int(n_samples * 0.30), (3, 12),  (3, 12),  (3, 11),  (35, 75)),   # coping
        (int(n_samples * 0.25), (8, 18),  (8, 18),  (6, 14),  (20, 60)),   # strain
        (int(n_samples * 0.15), (14, 27), (12, 21), (8, 16),  (0, 45)),    # severe
    ]

    rows: list[dict] = []
    for n, phq_r, gad_r, pss_r, who_r in strata_specs:
        for _ in range(n):
            phq9 = float(rng.uniform(*phq_r))
            gad7 = float(rng.uniform(*gad_r))
            pss4 = float(rng.uniform(*pss_r))
            who5_pct = float(rng.uniform(*who_r))

            mood, anxiety, stress, sleep, social, energy = _axes_from_scores(
                phq9, gad7, pss4, who5_pct, rng
            )
            label = _label_from_scores(phq9, gad7, pss4, who5_pct)

            rows.append({
                "phq9_raw": round(phq9, 2),
                "gad7_raw": round(gad7, 2),
                "pss4_raw": round(pss4, 2),
                "who5_pct": round(who5_pct, 2),
                "axis_mood": round(mood, 1),
                "axis_anxiety": round(anxiety, 1),
                "axis_stress": round(stress, 1),
                "axis_sleep": round(sleep, 1),
                "axis_social": round(social, 1),
                "axis_energy": round(energy, 1),
                "state": label,
            })

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Training & persistence
# ---------------------------------------------------------------------------
def train_wellness_classifier(
    df: pd.DataFrame | None = None,
    seed: int = config.RANDOM_SEED,
) -> ClassifierBundle:
    """Train a RandomForest on the synthetic dataset (or supplied df)."""
    if df is None:
        df = generate_synthetic_dataset(seed=seed)

    X = df[FEATURE_NAMES].values
    y = df["state"].values

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=seed
    )
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        random_state=seed,
        n_jobs=-1,
        class_weight="balanced",
    )
    model.fit(X_tr, y_tr)
    accuracy = float(accuracy_score(y_te, model.predict(X_te)))

    return ClassifierBundle(
        model=model,
        feature_names=list(FEATURE_NAMES),
        classes=list(model.classes_),
        accuracy=accuracy,
    )


def save_bundle(bundle: ClassifierBundle, path: Path = MODEL_PATH) -> None:
    config.ensure_directories()
    joblib.dump(bundle, path)


def load_bundle(path: Path = MODEL_PATH) -> ClassifierBundle:
    return joblib.load(path)


def get_or_train_classifier(force_retrain: bool = False) -> ClassifierBundle:
    """Return a cached classifier, training one if absent."""
    if not force_retrain and MODEL_PATH.exists():
        try:
            return load_bundle()
        except Exception:
            # Corrupt or version-mismatched cache — retrain.
            pass
    bundle = train_wellness_classifier()
    save_bundle(bundle)
    return bundle


# ---------------------------------------------------------------------------
# Prediction
# ---------------------------------------------------------------------------
def predict_state(
    bundle: ClassifierBundle,
    scoring: ScoringResult,
) -> WellnessPrediction:
    """Predict wellness state from a ScoringResult."""
    features = np.array([feature_vector(scoring)])
    probas = bundle.model.predict_proba(features)[0]
    classes = bundle.classes

    proba_map = {cls: float(p) for cls, p in zip(classes, probas)}
    # Ensure all 4 states are present in the map (even if model never saw one)
    for s in WELLNESS_STATES:
        proba_map.setdefault(s, 0.0)

    top_state = max(proba_map, key=proba_map.get)
    confidence = proba_map[top_state]

    # Hard safety override: if PHQ-9 Q9 was nonzero, escalate to Needs Support
    if scoring.safety_flag and top_state != "Needs Support":
        # Re-rank: Needs Support takes priority but keep the model's proba shape
        proba_map["Needs Support"] = max(proba_map["Needs Support"], 0.55)
        # Re-normalize so distribution still sums ~ 1
        total = sum(proba_map.values())
        if total > 0:
            proba_map = {k: v / total for k, v in proba_map.items()}
        top_state = "Needs Support"
        confidence = proba_map[top_state]

    return WellnessPrediction(
        state=top_state,
        state_i18n_key=STATE_TO_I18N[top_state],
        probabilities={s: round(proba_map.get(s, 0.0), 3) for s in WELLNESS_STATES},
        confidence=round(confidence, 3),
        is_uncertain=confidence < LOW_CONFIDENCE_THRESHOLD,
    )


__all__ = [
    "WELLNESS_STATES",
    "STATE_TO_I18N",
    "MODEL_PATH",
    "ClassifierBundle",
    "WellnessPrediction",
    "generate_synthetic_dataset",
    "train_wellness_classifier",
    "save_bundle",
    "load_bundle",
    "get_or_train_classifier",
    "predict_state",
]
