"""Routes page: Fast vs Balanced vs Economic, compared."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="GoalRoute · Routes", page_icon="🛣️", layout="wide")
st.title("Routes")

routes = st.session_state.get("routes")
if not routes:
    st.info("Run an analysis on the home page first — the routes appear here.")
    st.stop()

recommended = st.session_state["recommended"]
st.success(st.session_state["reason"])

cols = st.columns(3)
for col, route in zip(cols, routes):
    with col:
        marker = " ⭐" if route.key == recommended.key else ""
        st.subheader(route.label + marker)
        st.metric("Time", f"{route.duration_days:.0f} days",
                  f"ETA {route.eta.strftime('%d %b %Y')}")
        st.metric("Execution cost", f"{route.execution_tokens:,} tokens",
                  f"{route.tokens_per_day:,}/day")
        st.metric("Quality", f"{route.quality:.0f}/100")

fig = go.Figure()
fig.add_bar(name="Execution tokens", x=[r.label for r in routes],
            y=[r.execution_tokens for r in routes], marker_color="#2c6b4f")
fig.add_bar(name="Duration (days ×10k, for scale)", x=[r.label for r in routes],
            y=[r.duration_days * 10000 for r in routes], marker_color="#c8a24a")
fig.update_layout(barmode="group", height=420,
                  title="Route comparison — cost vs time",
                  margin=dict(l=20, r=20, t=60, b=20))
st.plotly_chart(fig, use_container_width=True)
