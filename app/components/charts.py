"""Reusable themed Plotly chart helpers."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from app.theme import get_palette, get_theme_colors


def _apply_layout(fig: go.Figure, title: str | None = None) -> go.Figure:
    t = get_theme_colors()
    grid = t.get("subtle", t["muted"])
    fig.update_layout(
        title=title,
        title_font=dict(color=t["accent"], size=18),
        plot_bgcolor=t["background"],
        paper_bgcolor=t["background"],
        font=dict(color=t["text"]),
        legend=dict(bgcolor=t["secondary_bg"], bordercolor=grid, font=dict(color=t["text"])),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    fig.update_xaxes(gridcolor=grid, zeroline=False)
    fig.update_yaxes(gridcolor=grid, zeroline=False)
    return fig


def line_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str | None = None,
    title: str | None = None,
) -> go.Figure:
    fig = px.line(df, x=x, y=y, color=color, markers=True, color_discrete_sequence=get_palette())
    return _apply_layout(fig, title)


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str | None = None,
    title: str | None = None,
) -> go.Figure:
    fig = px.bar(df, x=x, y=y, color=color, color_discrete_sequence=get_palette())
    return _apply_layout(fig, title)


def heatmap(
    df: pd.DataFrame,
    x: str,
    y: str,
    z: str,
    title: str | None = None,
) -> go.Figure:
    pivot = df.pivot_table(index=y, columns=x, values=z, aggfunc="mean")
    palette = get_palette()
    colorscale = [[0, palette[2]], [0.5, palette[0]], [1, palette[1]]]
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns,
        y=pivot.index,
        colorscale=colorscale,
        colorbar=dict(title=z),
    ))
    return _apply_layout(fig, title)


def forecast_chart(
    history: pd.DataFrame,
    forecast: pd.DataFrame,
    title: str | None = None,
) -> go.Figure:
    palette = get_palette()
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=history["year"], y=history["suicide_rate"],
        mode="lines+markers", name="Historical",
        line=dict(color=palette[0], width=3),
    ))

    fig.add_trace(go.Scatter(
        x=forecast["year"], y=forecast["predicted_rate"],
        mode="lines+markers", name="Forecast",
        line=dict(color=palette[1], width=3, dash="dash"),
    ))

    fig.add_trace(go.Scatter(
        x=list(forecast["year"]) + list(forecast["year"][::-1]),
        y=list(forecast["upper"]) + list(forecast["lower"][::-1]),
        fill="toself",
        fillcolor=f"rgba(63,167,225,0.15)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Confidence",
        showlegend=True,
    ))

    return _apply_layout(fig, title)
