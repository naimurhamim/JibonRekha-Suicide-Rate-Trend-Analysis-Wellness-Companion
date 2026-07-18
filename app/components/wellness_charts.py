"""Themed Plotly chart helpers specific to the wellness section."""
from __future__ import annotations

from typing import Mapping

import pandas as pd
import plotly.graph_objects as go

from app.theme import get_palette, get_theme_colors


# ---------------------------------------------------------------------------
# State color palette (theme-aware)
# ---------------------------------------------------------------------------
def state_colors() -> dict[str, str]:
    """Wellness state → color mapping, theme-tinted."""
    t = get_theme_colors()
    return {
        # Soft green → primary → amber → warm red
        "Thriving": "#4CAF7C" if t["background"] == "#FFFFFF" else "#7FD4A8",
        "Coping Well": t["primary"],
        "Feeling the Strain": "#F2A23C",
        "Needs Support": "#E04A4A" if t["background"] == "#FFFFFF" else "#F08080",
    }


def _apply_layout(fig: go.Figure, title: str | None = None) -> go.Figure:
    t = get_theme_colors()
    grid = t.get("subtle", t["muted"])
    fig.update_layout(
        title=title,
        title_font=dict(color=t["accent"], size=16),
        plot_bgcolor=t["background"],
        paper_bgcolor=t["background"],
        font=dict(color=t["text"]),
        legend=dict(bgcolor=t["secondary_bg"], bordercolor=grid, font=dict(color=t["text"])),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


# ---------------------------------------------------------------------------
# Wellness score gauge (circular ring)
# ---------------------------------------------------------------------------
def wellness_score_gauge(score: float, label: str) -> go.Figure:
    """Big circular score 0-100 with theme-aware ring."""
    t = get_theme_colors()

    if score >= 75:
        color = state_colors()["Thriving"]
    elif score >= 55:
        color = state_colors()["Coping Well"]
    elif score >= 35:
        color = state_colors()["Feeling the Strain"]
    else:
        color = state_colors()["Needs Support"]

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number=dict(suffix="", font=dict(color=t["accent"], size=44)),
        title=dict(text=label, font=dict(color=t["text"], size=14)),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor=t.get("subtle", t["muted"]),
                      tickfont=dict(color=t["text"])),
            bar=dict(color=color, thickness=0.28),
            bgcolor=t["secondary_bg"],
            borderwidth=0,
            steps=[
                dict(range=[0, 35], color="rgba(224,74,74,0.22)"),
                dict(range=[35, 55], color="rgba(242,162,60,0.22)"),
                dict(range=[55, 75], color="rgba(63,167,225,0.22)"),
                dict(range=[75, 100], color="rgba(76,175,124,0.24)"),
            ],
        ),
    ))
    fig.update_layout(
        paper_bgcolor=t["background"],
        font=dict(color=t["text"]),
        margin=dict(l=10, r=10, t=10, b=10),
        height=260,
    )
    return fig


# ---------------------------------------------------------------------------
# Radar chart of 6 wellness axes
# ---------------------------------------------------------------------------
def wellness_radar(axes: Mapping[str, float], axis_labels: dict[str, str], title: str | None = None) -> go.Figure:
    """6-axis radar in the active theme colors.

    `axes` keys: mood, anxiety, stress, sleep, social, energy.
    `axis_labels` provides the localized display labels.
    """
    t = get_theme_colors()
    palette = get_palette()
    order = ["mood", "anxiety", "stress", "sleep", "social", "energy"]
    values = [axes.get(k, 0.0) for k in order]
    labels = [axis_labels.get(k, k.title()) for k in order]
    # Close the polygon by repeating the first point
    values_closed = values + [values[0]]
    labels_closed = labels + [labels[0]]

    fig = go.Figure(go.Scatterpolar(
        r=values_closed,
        theta=labels_closed,
        fill="toself",
        line=dict(color=palette[0], width=2),
        fillcolor=f"rgba(63,167,225,0.25)" if t["background"] == "#FFFFFF" else "rgba(212,175,55,0.25)",
        name="You",
    ))
    grid = t.get("subtle", t["muted"])
    fig.update_layout(
        polar=dict(
            bgcolor=t["secondary_bg"],
            radialaxis=dict(
                visible=True, range=[0, 100],
                tickfont=dict(color=t["text"]),
                gridcolor=grid,
            ),
            angularaxis=dict(
                tickfont=dict(color=t["text"], size=12),
                gridcolor=grid,
            ),
        ),
        showlegend=False,
    )
    return _apply_layout(fig, title)


# ---------------------------------------------------------------------------
# Probability bar (4 wellness states)
# ---------------------------------------------------------------------------
def state_probability_bar(
    probabilities: Mapping[str, float],
    state_label_map: dict[str, str],
    title: str | None = None,
) -> go.Figure:
    """Horizontal bar of state probabilities, colored by state."""
    states = list(probabilities.keys())
    probs = [probabilities[s] for s in states]
    colors = [state_colors().get(s, "#888") for s in states]
    labels = [state_label_map.get(s, s) for s in states]

    fig = go.Figure(go.Bar(
        x=probs,
        y=labels,
        orientation="h",
        marker=dict(color=colors),
        text=[f"{p * 100:.0f}%" for p in probs],
        textposition="outside",
        cliponaxis=False,
    ))
    t = get_theme_colors()
    grid = t.get("subtle", t["muted"])
    fig.update_xaxes(range=[0, 1.05], gridcolor=grid, tickformat=".0%")
    fig.update_yaxes(gridcolor=grid)
    fig.update_layout(height=260)
    return _apply_layout(fig, title)


# ---------------------------------------------------------------------------
# History line chart (wellness score over time)
# ---------------------------------------------------------------------------
def history_line_chart(history_df: pd.DataFrame, title: str | None = None) -> go.Figure:
    """history_df columns: timestamp (datetime), wellness_score (0-100), state."""
    palette = get_palette()
    fig = go.Figure(go.Scatter(
        x=history_df["timestamp"],
        y=history_df["wellness_score"],
        mode="lines+markers",
        line=dict(color=palette[0], width=3),
        marker=dict(size=10, color=palette[1]),
        text=history_df.get("state", ""),
        hovertemplate="%{x|%b %d, %Y %H:%M}<br>Score: %{y:.1f}<br>%{text}<extra></extra>",
    ))
    t = get_theme_colors()
    grid = t.get("subtle", t["muted"])
    fig.update_yaxes(range=[0, 100], gridcolor=grid)
    fig.update_xaxes(gridcolor=grid)
    return _apply_layout(fig, title)
