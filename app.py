"""GoalRoute — From Goal To Completion.

Run with:  streamlit run app.py
"""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import streamlit as st
import yaml

from planner import (
    GoalEstimator,
    PlanningBurnTracker,
    RouteEngine,
    TokenBatteryEngine,
    goal_fuel_score,
    recommend_route,
)
from planner.scoring import score_band

ROOT = Path(__file__).parent


@st.cache_resource
def load_config() -> dict:
    return yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))


def gauge(value: float, title: str, color: str) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            title={"text": title},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": color},
                "steps": [
                    {"range": [0, 40], "color": "#f6d7d7"},
                    {"range": [40, 70], "color": "#f9ecd2"},
                    {"range": [70, 100], "color": "#d9ecd9"},
                ],
            },
        )
    )
    fig.update_layout(height=260, margin=dict(l=20, r=20, t=50, b=10))
    return fig


def main() -> None:
    st.set_page_config(page_title="GoalRoute", page_icon="🧭", layout="wide")
    config = load_config()
    engine = TokenBatteryEngine.from_config(config)
    estimator = GoalEstimator(config)
    router = RouteEngine(config)
    tracker = PlanningBurnTracker(ROOT / "data" / "burn_log.json")

    st.title("🧭 GoalRoute")
    st.caption("From Goal To Completion — planning is fuel too, so we meter it.")

    goal = st.text_input(
        "Destination (your goal)",
        value="Create a CRM for UPS",
        placeholder="e.g. Build a booking platform for golf clubs",
    )
    if not goal.strip():
        st.info("Enter a goal to calculate the route.")
        return

    estimate = estimator.estimate(goal)
    routes = router.routes(estimate)
    recommended, reason = recommend_route(estimate, engine, routes)
    score = goal_fuel_score(estimate, engine, recommended)

    # Keep the analysis in session so the other pages can show the same trip.
    st.session_state.update(
        estimate=estimate, routes=routes, recommended=recommended,
        reason=reason, score=score,
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Destination", estimate.size, f"complexity {estimate.complexity}/10")
    col2.metric("Planning Cost", f"{estimate.planning.total:,} tokens",
                f"{estimate.planning_overhead_pct}% overhead")
    col3.metric("Execution Cost", f"{recommended.execution_tokens:,} tokens",
                recommended.label.split("—")[1].strip())
    col4.metric("ETA", recommended.eta.strftime("%d %b %Y"),
                f"{recommended.duration_days:.0f} days")

    left, right = st.columns(2)
    with left:
        st.plotly_chart(gauge(score, "Goal Fuel Score", "#2c6b4f"),
                        use_container_width=True)
        st.write(f"**{score_band(score)}** · confidence {estimate.confidence_pct:.0f}%")
    with right:
        st.plotly_chart(gauge(engine.fleet_charge_pct, "Fleet Battery", "#1e4634"),
                        use_container_width=True)
        st.write(
            f"**{engine.total_available:,}** of {engine.total_capacity:,} tokens "
            f"available across {len(engine.batteries)} models · "
            f"weighted efficiency {engine.weighted_efficiency}"
        )

    st.subheader("Recommended route")
    st.success(reason)
    st.write(
        "Complexity signals detected: " + ", ".join(estimate.signals) + ". "
        f"Planning breakdown — prompt analysis {estimate.planning.prompt_analysis:,}, "
        f"reasoning {estimate.planning.reasoning:,} "
        f"({estimate.planning.burn_rate_pct}% of planning), "
        f"plan generation {estimate.planning.plan_generation:,}."
    )

    if st.button("Log this analysis in the Planning Burn Tracker"):
        tracker.record(estimate)
        st.toast("Analysis logged.")

    st.subheader("Planning Burn Tracker")
    b1, b2, b3, b4 = st.columns(4)
    b1.metric("Projects analysed", tracker.projects_analysed)
    b2.metric("Total planning tokens", f"{tracker.total_planning_tokens:,}")
    b3.metric("Total execution tokens", f"{tracker.total_execution_tokens:,}")
    b4.metric("Planning overhead", f"{tracker.planning_overhead_pct}%")


if __name__ == "__main__":
    main()
