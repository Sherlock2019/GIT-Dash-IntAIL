import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from pathlib import Path
from repo_health_metrics import load_repo_health

try:
    from theme_manager import get_theme
    THEME_AVAILABLE = True
except ImportError:
    THEME_AVAILABLE = False


def bmw_gauge(title, percent, theme):
    """Create a BMW-style gauge using the theme system"""
    color_good = theme["good"]
    color_warn = theme["warn"]
    color_bad = theme["bad"]
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=percent,
        title={"text": title, "font": {"size": 22, "color": theme["text"]}},
        number={"suffix": "%", "font": {"color": theme["text"], "size": 46}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": theme["text"]},
            "bgcolor": theme["bg"],
            "bar": {"color": theme["accent"]},
            "steps": [
                {"range": [0, 40], "color": color_bad},
                {"range": [40, 70], "color": color_warn},
                {"range": [70, 100], "color": color_good},
            ],
            "threshold": {
                "line": {"color": theme["accent_glow"], "width": 6},
                "thickness": 0.8,
                "value": percent
            }
        }
    ))

    fig.update_layout(
        paper_bgcolor=theme["chart_bg"],
        plot_bgcolor=theme["chart_bg"],
        margin=dict(l=5, r=5, t=40, b=5),
        font=dict(color=theme["text"]),
        xaxis_gridcolor=theme["chart_grid"],
        yaxis_gridcolor=theme["chart_grid"]
    )
    return fig


def categorize_drift_detail(detail: str) -> str:
    """Derive a status label from the drift report text."""
    text = detail.lower()
    if not text:
        return "Unknown"
    if "skipped" in text:
        return "Skipped"
    if "cluster reachable" in text:
        return "Connected"
    if "drift comparison generated" in text:
        return "Captured"
    if "drift" in text:
        return "Alert"
    return "Info"


def load_drift_indicators(report_dir):
    """Parse the latest drift-report.md into indicator rows."""
    if not report_dir:
        return pd.DataFrame()
    drift_file = Path(report_dir) / "drift-report.md"
    if not drift_file.exists():
        return pd.DataFrame()

    rows = []
    current_section = None
    buffer = []
    for raw_line in drift_file.read_text().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("## "):
            if current_section:
                details = " ".join(buffer).strip()
                rows.append({
                    "Indicator": current_section,
                    "Status": categorize_drift_detail(details),
                    "Details": details
                })
            current_section = line[3:].strip()
            buffer = []
            continue
        if line.startswith("# "):
            continue
        buffer.append(line)

    if current_section:
        details = " ".join(buffer).strip()
        rows.append({
            "Indicator": current_section,
            "Status": categorize_drift_detail(details),
            "Details": details
        })

    return pd.DataFrame(rows)


def render_repo_health_gauges(theme=None, repo_path=None, report_dir=None):
    """Render repo deviation gauges using the theme system"""
    st.subheader("🏎 Repository Deviation Dashboard")

    st.markdown(
        """
        **Gauge explanations:**
        - **Branch Balance** reflects how evenly commits are spread across active branches; lower imbalance (higher score) means fewer single-branch bottlenecks.
        - **Branch Staleness** warns when branches go long periods without commits; the score drops as the average branch age grows.
        - **Hotspot Concentration** flags when very few files soak up the majority of edits, indicating potential technical debt or risky hotspots.
        """
    )

    # Get theme from theme manager if not provided
    if theme is None:
        if THEME_AVAILABLE:
            theme = get_theme()
        else:
            # Fallback theme
            theme = {
                "bg": "#000000",
                "card": "rgba(15, 15, 15, 0.85)",
                "text": "#EAF6FF",
                "accent": "#00A8FF",
                "accent_glow": "rgba(0, 168, 255, 0.65)",
                "good": "#00FFCC",
                "warn": "#FFB300",
                "bad": "#FF4D4D",
                "chart_bg": "#000000",
                "chart_grid": "#333333",
            }

    data = load_repo_health(repo_path)

    col1, col2, col3 = st.columns(3)

    with col1:
        balance_meta = data.get("Branch Balance", {}).get("raw", {})
        st.plotly_chart(
            bmw_gauge("Branch Balance", data["Branch Balance"]["pct"], theme),
            use_container_width=True
        )
        top_share = balance_meta.get("top_share", 0.0)
        branch_count = balance_meta.get("branches", 0)
        st.caption(
            f"Top branch share: {top_share*100:.1f}% across {branch_count} branches"
        )
        metric_cols = st.columns(2)
        with metric_cols[0]:
            st.metric("Top branch share", f"{top_share*100:.1f}%")
        with metric_cols[1]:
            total_commits = balance_meta.get("total_commits", 0)
            st.metric("Commits tracked", f"{int(total_commits):,}")

    with col2:
        staleness_meta = data.get("Branch Staleness", {}).get("raw", 0)
        st.plotly_chart(
            bmw_gauge("Branch Staleness", data["Branch Staleness"]["pct"], theme),
            use_container_width=True
        )
        st.caption(
            f"Avg. branch age: {staleness_meta:.1f} days since last commit"
        )
        age_cols = st.columns(2)
        with age_cols[0]:
            st.metric("Average branch age", f"{staleness_meta:.1f} days")
        with age_cols[1]:
            st.metric("Active branches", f"{branch_count}")

    with col3:
        hotspot_meta = data.get("Hotspot Concentration", {}).get("raw", {})
        st.plotly_chart(
            bmw_gauge("Hotspot Concentration", data["Hotspot Concentration"]["pct"], theme),
            use_container_width=True
        )
        hotspot_share = hotspot_meta.get("top_share", 0.0)
        top_file = hotspot_meta.get("top_file", "N/A")
        st.caption(
            f"{top_file} accounts for {hotspot_share*100:.1f}% of recent changes"
        )
        hotspot_cols = st.columns(2)
        with hotspot_cols[0]:
            top_changes = hotspot_meta.get("top_changes", 0)
            st.metric("Top file edits", f"{int(top_changes):,}")
        with hotspot_cols[1]:
            total_changes = hotspot_meta.get("total_changes", 0)
            st.metric("Total change entries", f"{int(total_changes):,}")

    drift_df = load_drift_indicators(report_dir)
    st.markdown("### Drift Indicators & Alerts")
    if not drift_df.empty:
        st.dataframe(
            drift_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Indicator": st.column_config.TextColumn("Indicator", width="medium"),
                "Status": st.column_config.TextColumn("Status", width="small"),
                "Details": st.column_config.TextColumn("Details", width="large"),
            }
        )
    else:
        st.info("No drift report found for the latest scan. Run drift detection to populate this table.")
