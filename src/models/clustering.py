"""K-Means based risk clustering for divisions."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from .. import config


@dataclass
class ClusterResult:
    assignments: pd.DataFrame   # division, cluster, risk_level, mean_rate, ...
    centroids: pd.DataFrame
    feature_names: list[str]


def _build_feature_table(df: pd.DataFrame) -> pd.DataFrame:
    grouped = df.groupby("division").agg(
        avg_rate=("suicide_rate", "mean"),
        max_rate=("suicide_rate", "max"),
        avg_unemployment=("unemployment_rate", "mean"),
        avg_gdp=("gdp_per_capita", "mean"),
        avg_literacy=("literacy_rate", "mean"),
    ).reset_index()
    return grouped


def cluster_divisions(
    df: pd.DataFrame,
    n_clusters: int = config.N_RISK_CLUSTERS,
) -> ClusterResult:
    features = _build_feature_table(df)
    feature_cols = ["avg_rate", "max_rate", "avg_unemployment", "avg_gdp", "avg_literacy"]
    X = features[feature_cols].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    km = KMeans(n_clusters=n_clusters, random_state=config.RANDOM_SEED, n_init=10)
    features["cluster"] = km.fit_predict(X_scaled)

    # Map clusters to risk_level by avg_rate ranking
    cluster_avg = features.groupby("cluster")["avg_rate"].mean().sort_values()
    rank_map = {c: i for i, c in enumerate(cluster_avg.index)}
    features["risk_level"] = features["cluster"].map(
        lambda c: config.RISK_LABELS[rank_map[c]]
    )

    centroids = pd.DataFrame(
        scaler.inverse_transform(km.cluster_centers_),
        columns=feature_cols,
    )
    centroids["cluster"] = range(n_clusters)
    centroids["risk_level"] = centroids["cluster"].map(
        lambda c: config.RISK_LABELS[rank_map[c]]
    )

    return ClusterResult(
        assignments=features.sort_values("avg_rate", ascending=False).reset_index(drop=True),
        centroids=centroids,
        feature_names=feature_cols,
    )
