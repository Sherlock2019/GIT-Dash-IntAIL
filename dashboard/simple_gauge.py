import streamlit as st


def simple_gauge(label, value, threshold_low=40, threshold_high=80):
    """
    Beginner-friendly gauge: 0-40 red, 40-80 yellow, above 80 green.
    """
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        numeric = 0.0

    if numeric < threshold_low:
        emoji = "🔴"
        color = "#e74c3c"
        status = "Bad"
    elif numeric < threshold_high:
        emoji = "🟡"
        color = "#f1c40f"
        status = "OK"
    else:
        emoji = "🟢"
        color = "#2ecc71"
        status = "Good"

    display_value = f"{numeric:.1f}" if numeric % 1 else f"{int(numeric)}"
    st.markdown(
        f"""
        <div style="background:{color}; padding:20px; border-radius:14px; text-align:center; color:white;">
            <div style="font-size:44px;">{emoji}</div>
            <div style="font-size:22px; font-weight:700; margin-top:6px;">{label}</div>
            <div style="font-size:34px; margin-top:10px;">{display_value}%</div>
            <div style="font-size:18px;">Status: <b>{status}</b></div>
        </div>
        """,
        unsafe_allow_html=True
    )
