"""Overview / KPI dashboard."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.charts import bar_chart, line_chart
from src.eda import summary_stats, top_divisions, yearly_trend


def render(df: pd.DataFrame) -> None:
    st.subheader("Overview")

    # Data provenance banner
    if "is_projected" in df.columns and df["is_projected"].any():
        real_max = int(df.loc[~df["is_projected"], "year"].max())
        proj_years = sorted(int(y) for y in df.loc[df["is_projected"], "year"].unique())
        st.info(
            "**Data source:** World Bank Open Data + WHO Global Health Observatory "
            f"(observed 2000–{real_max}). Subnational and age-group splits use "
            "documented incidence proportions from peer-reviewed Bangladesh studies "
            f"(Mashreky 2013, Khan 2017, Arafat 2021). "
            f"Years {proj_years[0]}–{proj_years[-1]} are linearly projected from the "
            "5-year trend pending the next WHO update."
        )

    stats = summary_stats(df)
    
    # Animated KPI Cards
    import streamlit.components.v1 as components
    
    kpi_html = f"""
    <div style="display: flex; gap: 1rem; justify-content: space-between; font-family: sans-serif;">
        <!-- Card 1 -->
        <div style="flex: 1; background: #FFFFFF; padding: 1.5rem; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.05); position: relative;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
                <p style="margin: 0; color: #718096; font-size: 0.95rem; font-weight: 500;">Latest Year ({stats['latest_year']})</p>
                <div style="background: #FEF9E7; padding: 6px; border-radius: 6px; color: #B7791F;">
                    <svg width="16" height="16" fill="currentColor" viewBox="0 0 16 16"><path d="M8 15A7 7 0 1 1 8 1a7 7 0 0 1 0 14m0 1A8 8 0 1 0 8 0a8 8 0 0 0 0 16"/></svg>
                </div>
            </div>
            <div style="display: flex; align-items: baseline; gap: 10px;">
                <h2 style="margin: 0; color: #2D3748; font-size: 2.2rem; font-weight: 600;" class="count-up" data-target="{stats['latest_rate']}">0</h2>
                <span style="background: #E6FFFA; color: #38B2AC; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem; font-weight: 600;">per 100k</span>
            </div>
            <div style="margin-top: 1.5rem; display: flex; justify-content: space-between; align-items: flex-end;">
                <p style="margin: 0; color: #A0AEC0; font-size: 0.8rem;">Total records in pipeline.</p>
                <div style="background: #F4D03F; width: 24px; height: 24px; border-radius: 4px; display: flex; justify-content: center; align-items: center; color: white;">
                    <svg width="12" height="12" fill="currentColor" viewBox="0 0 16 16"><path fill-rule="evenodd" d="M1 8a.5.5 0 0 1 .5-.5h11.793l-3.147-3.146a.5.5 0 0 1 .708-.708l4 4a.5.5 0 0 1 0 .708l-4 4a.5.5 0 0 1-.708-.708L13.293 8.5H1.5A.5.5 0 0 1 1 8"/></svg>
                </div>
            </div>
        </div>
        
        <!-- Card 2 -->
        <div style="flex: 1; background: #FFFFFF; padding: 1.5rem; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.05); position: relative;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
                <p style="margin: 0; color: #718096; font-size: 0.95rem; font-weight: 500;">Overall Change</p>
                <div style="background: #FEF9E7; padding: 6px; border-radius: 6px; color: #B7791F;">
                    <svg width="16" height="16" fill="currentColor" viewBox="0 0 16 16"><path d="M3 0h10a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2v-1h1v1a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1V2a1 1 0 0 0-1-1H3a1 1 0 0 0-1 1v1H1V2a2 2 0 0 1 2-2"/></svg>
                </div>
            </div>
            <div style="display: flex; align-items: baseline; gap: 10px;">
                <h2 style="margin: 0; color: #2D3748; font-size: 2.2rem; font-weight: 600;"><span class="count-up" data-target="{stats['overall_change_pct']}">0</span>%</h2>
                <span style="background: #E6FFFA; color: #38B2AC; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem; font-weight: 600;">since {stats['earliest_year']}</span>
            </div>
            <div style="margin-top: 1.5rem; display: flex; justify-content: space-between; align-items: flex-end;">
                <p style="margin: 0; color: #A0AEC0; font-size: 0.8rem;">Change in suicide rate.</p>
                <div style="background: #F4D03F; width: 24px; height: 24px; border-radius: 4px; display: flex; justify-content: center; align-items: center; color: white;">
                    <svg width="12" height="12" fill="currentColor" viewBox="0 0 16 16"><path fill-rule="evenodd" d="M1 8a.5.5 0 0 1 .5-.5h11.793l-3.147-3.146a.5.5 0 0 1 .708-.708l4 4a.5.5 0 0 1 0 .708l-4 4a.5.5 0 0 1-.708-.708L13.293 8.5H1.5A.5.5 0 0 1 1 8"/></svg>
                </div>
            </div>
        </div>
        
        <!-- Card 3 -->
        <div style="flex: 1; background: #FFFFFF; padding: 1.5rem; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.05); position: relative;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
                <p style="margin: 0; color: #718096; font-size: 0.95rem; font-weight: 500;">Peak Year ({stats['peak_year']})</p>
                <div style="background: #FEF9E7; padding: 6px; border-radius: 6px; color: #B7791F;">
                    <svg width="16" height="16" fill="currentColor" viewBox="0 0 16 16"><path d="M12.5 0H5.914a1.5 1.5 0 0 0-1.06.44L2.439 2.853A1.5 1.5 0 0 0 2 3.914V14.5A1.5 1.5 0 0 0 3.5 16h9a1.5 1.5 0 0 0 1.5-1.5v-13A1.5 1.5 0 0 0 12.5 0m-7 2.75a.75.75 0 0 1 .75-.75h5a.75.75 0 0 1 .75.75v10a.75.75 0 0 1-.75.75h-5a.75.75 0 0 1-.75-.75z"/></svg>
                </div>
            </div>
            <div style="display: flex; align-items: baseline; gap: 10px;">
                <h2 style="margin: 0; color: #2D3748; font-size: 2.2rem; font-weight: 600;" class="count-up" data-target="{stats['peak_rate']}">0</h2>
                <span style="background: #FFF5F5; color: #E53E3E; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem; font-weight: 600;">per 100k</span>
            </div>
            <div style="margin-top: 1.5rem; display: flex; justify-content: space-between; align-items: flex-end;">
                <p style="margin: 0; color: #A0AEC0; font-size: 0.8rem;">Highest recorded rate.</p>
                <div style="background: #F4D03F; width: 24px; height: 24px; border-radius: 4px; display: flex; justify-content: center; align-items: center; color: white;">
                    <svg width="12" height="12" fill="currentColor" viewBox="0 0 16 16"><path fill-rule="evenodd" d="M1 8a.5.5 0 0 1 .5-.5h11.793l-3.147-3.146a.5.5 0 0 1 .708-.708l4 4a.5.5 0 0 1 0 .708l-4 4a.5.5 0 0 1-.708-.708L13.293 8.5H1.5A.5.5 0 0 1 1 8"/></svg>
                </div>
            </div>
        </div>
        
        <!-- Card 4 -->
        <div style="flex: 1; background: #FFFFFF; padding: 1.5rem; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.05); position: relative;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
                <p style="margin: 0; color: #718096; font-size: 0.95rem; font-weight: 500;">Total Records</p>
                <div style="background: #FEF9E7; padding: 6px; border-radius: 6px; color: #B7791F;">
                    <svg width="16" height="16" fill="currentColor" viewBox="0 0 16 16"><path d="M11 2a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v12h.5a.5.5 0 0 1 0 1H.5a.5.5 0 0 1 0-1H1v-3a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v3h1V7a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v7h1z"/></svg>
                </div>
            </div>
            <div style="display: flex; align-items: baseline; gap: 10px;">
                <h2 style="margin: 0; color: #2D3748; font-size: 2.2rem; font-weight: 600;" class="count-up" data-target="{stats['total_records']}">0</h2>
                <span style="background: #EBF8FF; color: #3182CE; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem; font-weight: 600;">Total</span>
            </div>
            <div style="margin-top: 1.5rem; display: flex; justify-content: space-between; align-items: flex-end;">
                <p style="margin: 0; color: #A0AEC0; font-size: 0.8rem;">Data points collected.</p>
                <div style="background: #F4D03F; width: 24px; height: 24px; border-radius: 4px; display: flex; justify-content: center; align-items: center; color: white;">
                    <svg width="12" height="12" fill="currentColor" viewBox="0 0 16 16"><path fill-rule="evenodd" d="M1 8a.5.5 0 0 1 .5-.5h11.793l-3.147-3.146a.5.5 0 0 1 .708-.708l4 4a.5.5 0 0 1 0 .708l-4 4a.5.5 0 0 1-.708-.708L13.293 8.5H1.5A.5.5 0 0 1 1 8"/></svg>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        const counters = document.querySelectorAll('.count-up');
        const speed = 200; 
        
        counters.forEach(counter => {{
            const target = +counter.getAttribute('data-target');
            const inc = target / speed;
            
            const updateCount = () => {{
                const count = +counter.innerText.replace(/,/g, '');
                if (count < target) {{
                    counter.innerText = (count + inc).toFixed(target % 1 === 0 ? 0 : 2);
                    setTimeout(updateCount, 1);
                }} else {{
                    counter.innerText = target.toLocaleString(undefined, {{ minimumFractionDigits: target % 1 === 0 ? 0 : 2, maximumFractionDigits: 2 }});
                }}
            }};
            
            updateCount();
        }});
    </script>
    """
    
    components.html(kpi_html, height=220)

    st.markdown("### National yearly suicide rate")
    trend = yearly_trend(df)
    st.plotly_chart(
        line_chart(trend, x="year", y="suicide_rate", title="Suicide rate per 100,000 (Bangladesh)", show_events=True),
        use_container_width=True,
    )

    st.markdown("### Division Map by Suicide Rate (Latest Year)")
    latest_year = int(df["year"].max())
    
    from app.components.charts import bangladesh_map
    st.plotly_chart(
        bangladesh_map(df, year=latest_year),
        use_container_width=True,
    )

    with st.expander("Show raw aggregated data"):
        st.dataframe(trend, use_container_width=True)
