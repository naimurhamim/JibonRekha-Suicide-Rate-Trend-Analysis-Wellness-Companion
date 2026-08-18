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
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False)
    fig.update_yaxes(showgrid=True, gridcolor=grid, gridwidth=1, griddash="dot", zeroline=False, showline=False)
    return fig


def add_historical_events(fig: go.Figure) -> go.Figure:
    """Add vertical lines and annotations for key historical events."""
    events = {
        2008: "Global Financial Crisis",
        2020: "COVID-19 Pandemic"
    }
    
    t = get_theme_colors()
    annotation_color = t.get("muted", "#9A9A9A")
    
    for year, event_name in events.items():
        fig.add_vline(
            x=year,
            line_width=1.5,
            line_dash="dot",
            line_color=annotation_color,
            annotation_text=event_name,
            annotation_position="top left",
            annotation_font=dict(size=10, color=annotation_color)
        )
    return fig


def line_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str | None = None,
    title: str | None = None,
    show_events: bool = False,
) -> go.Figure:
    fig = px.line(df, x=x, y=y, color=color, markers=True, color_discrete_sequence=get_palette())
    fig = _apply_layout(fig, title)
    if show_events:
        fig = add_historical_events(fig)
    
    # Convertex style: smooth lines and fill
    fig.update_traces(
        line_shape='spline',
        fill='tozeroy',
        fillcolor='rgba(0, 191, 255, 0.1)', # Very light cyan gradient-like fill
        mode='lines+markers'
    )
    
    # Improve tooltips
    fig.update_traces(
        hovertemplate="<br>".join([
            "<b>Year: %{x}</b>",
            "Rate: %{y:.2f}",
        ])
    )
    if color:
        fig.update_traces(hovertemplate=f"<b>%{{fullData.name}}</b><br>Year: %{{x}}<br>Rate: %{{y:.2f}}")
        
    return fig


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

    fig.update_traces(
        hovertemplate="<br>".join([
            "<b>Year: %{x}</b>",
            "Rate: %{y:.2f}",
        ])
    )

    fig = _apply_layout(fig, title)
    return add_historical_events(fig)

def bangladesh_map(df: pd.DataFrame, year: int) -> go.Figure:
    """Render an interactive map of Bangladesh divisions using scatter_mapbox."""
    # Approximate coordinates for the 8 divisions
    coords = {
        "Dhaka": {"lat": 23.8103, "lon": 90.4125},
        "Chattogram": {"lat": 22.3569, "lon": 91.7832},
        "Khulna": {"lat": 22.8456, "lon": 89.5403},
        "Rajshahi": {"lat": 24.3636, "lon": 88.6241},
        "Barishal": {"lat": 22.7010, "lon": 90.3535},
        "Sylhet": {"lat": 24.8949, "lon": 91.8687},
        "Rangpur": {"lat": 25.7439, "lon": 89.2752},
        "Mymensingh": {"lat": 24.7471, "lon": 90.4203},
    }
    
    # Filter for the specific year and aggregate by division
    df_year = df[df["year"] == year].groupby("division", as_index=False)["suicide_rate"].mean()
    
    # Add lat/lon to dataframe
    df_year["lat"] = df_year["division"].map(lambda d: coords.get(d, {}).get("lat", 23.6850))
    df_year["lon"] = df_year["division"].map(lambda d: coords.get(d, {}).get("lon", 90.3563))
    
    palette = get_palette()
    
    fig = px.scatter_mapbox(
        df_year, 
        lat="lat", 
        lon="lon", 
        color="suicide_rate",
        size="suicide_rate",
        hover_name="division",
        hover_data={"lat": False, "lon": False, "suicide_rate": ":.2f"},
        color_continuous_scale=[palette[1], palette[0], palette[5]],
        size_max=30,
        zoom=5.5,
        center={"lat": 23.6850, "lon": 90.3563},
        mapbox_style="open-street-map",
        title=f"Division Suicide Rates in {year}"
    )
    
    fig.update_layout(
        margin=dict(l=0, r=0, t=50, b=0),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)"
    )
    
    return _apply_layout(fig, fig.layout.title.text)
