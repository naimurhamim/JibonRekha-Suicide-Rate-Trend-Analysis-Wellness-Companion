"""Risk classification (low / medium / high) using gradient-boosted trees."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from .. import config


FEATURE_COLS = [
    "year",
    "gdp_per_capita",
    "unemployment_rate",
    "literacy_rate",
    "population",
    "gender_code",
    "age_code",
    "division_code",
]


@dataclass
class ClassifierResult:
    model: RandomForestClassifier
    accuracy: float
    report: str
    feature_importance: pd.DataFrame
    risk_thresholds: tuple[float, float]
    encoders: dict


def _encode(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    encoders = {
        "gender": {g: i for i, g in enumerate(sorted(df["gender"].unique()))},
        "age_group": {a: i for i, a in enumerate(config.AGE_GROUPS)},
        "division": {d: i for i, d in enumerate(sorted(df["division"].unique()))},
    }
    df["gender_code"] = df["gender"].map(encoders["gender"])
    df["age_code"] = df["age_group"].map(encoders["age_group"])
    df["division_code"] = df["division"].map(encoders["division"])
    return df, encoders


def _label_risk(df: pd.DataFrame) -> tuple[pd.Series, tuple[float, float]]:
    """Convert continuous suicide_rate into 3-class risk by tertiles."""
    low_thr, high_thr = df["suicide_rate"].quantile([0.33, 0.66]).values
    labels = pd.cut(
        df["suicide_rate"],
        bins=[-np.inf, low_thr, high_thr, np.inf],
        labels=[0, 1, 2],
    ).astype(int)
    return labels, (float(low_thr), float(high_thr))


def train_classifier(df: pd.DataFrame) -> ClassifierResult:
    df, encoders = _encode(df)
    y, thresholds = _label_risk(df)
    X = df[FEATURE_COLS]

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=config.RANDOM_SEED, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=300,
        max_depth=12,
        random_state=config.RANDOM_SEED,
        n_jobs=-1,
    )
    model.fit(X_tr, y_tr)

    preds = model.predict(X_te)
    accuracy = accuracy_score(y_te, preds)
    report = classification_report(y_te, preds, target_names=["Low", "Medium", "High"])

    importance = (
        pd.DataFrame({"feature": FEATURE_COLS, "importance": model.feature_importances_})
        .sort_values("importance", ascending=False)
        .reset_index(drop=True)
    )

    return ClassifierResult(
        model=model,
        accuracy=accuracy,
        report=report,
        feature_importance=importance,
        risk_thresholds=thresholds,
        encoders=encoders,
    )


def predict_risk(
    result: ClassifierResult,
    sample: dict,
) -> dict:
    """Predict risk for a single record (dict of feature -> value)."""
    enc = result.encoders
    row = {
        "year": sample["year"],
        "gdp_per_capita": sample["gdp_per_capita"],
        "unemployment_rate": sample["unemployment_rate"],
        "literacy_rate": sample["literacy_rate"],
        "population": sample["population"],
        "gender_code": enc["gender"][sample["gender"]],
        "age_code": enc["age_group"][sample["age_group"]],
        "division_code": enc["division"][sample["division"]],
    }
    X = pd.DataFrame([row])[FEATURE_COLS]
    probs = result.model.predict_proba(X)[0]
    pred = int(np.argmax(probs))
    return {
        "risk_level": config.RISK_LABELS[pred],
        "probabilities": {
            config.RISK_LABELS[i]: round(float(p), 3) for i, p in enumerate(probs)
        },
    }
