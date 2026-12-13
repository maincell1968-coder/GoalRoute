"""Dashboard page: the trip at a glance, with the token pie chart."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="GoalRoute · Dashboard", page_icon="🧭", layout="wide")
st.title("Dashboard")

estimate = st.session_state.get("estimate")
if estimate is None:
    st.info("Run an analysis on the home page first — the dashboard shows that trip.")
    st.stop()

recommended = st.session_state["recommended"]
score = st.session_state["score"]

c1, c2, c3 = st.columns(3)
c1.metric("Destination", estimate.goal)
c2.metric("Goal Fuel Score", f"{score}/100")
c3.metric("ETA", recommended.eta.strftime("%d %b %Y"),
          f"{recommended.duration_days:.0f} days · {recommended.label}")

st.subheader("Where the fuel goes")
fig = go.Figure(
    go.Pie(
        labels=["Prompt analysis", "Reasoning", "Plan generation", "Execution"],
        values=[
            estimate.planning.prompt_analysis,
            estimate.planning.reasoning,
            estimate.planning.plan_generation,
            recommended.execution_tokens,
        ],
        hole=0.45,
    )
)
fig.update_layout(height=420, margin=dict(l=20, r=20, t=30, b=20))
st.plotly_chart(fig, use_container_width=True)
st.caption(
    f"Planning is {estimate.planning_overhead_pct}% of the total trip cost. "
    "GoalRoute's premise: that slice deserves a meter, not a shrug."
)
