"""Batteries page: every model in the fleet, charge and recharge forecast."""

from __future__ import annotations

from pathlib import Path

import streamlit as st
import yaml

from planner import TokenBatteryEngine

ROOT = Path(__file__).parent.parent

st.set_page_config(page_title="GoalRoute · Batteries", page_icon="🔋", layout="wide")
st.title("Token Batteries")

config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
engine = TokenBatteryEngine.from_config(config)
estimate = st.session_state.get("estimate")
needed = estimate.total_tokens if estimate else 150_000

st.write(
    f"Fleet charge **{engine.fleet_charge_pct}%** · "
    f"{engine.total_available:,} / {engine.total_capacity:,} tokens · "
    f"recharge wait for a {needed:,}-token trip: "
    f"**{engine.fleet_recharge_hours(needed):.0f}h**"
)

for battery in engine.batteries.values():
    st.subheader(f"{battery.name} — {battery.status}")
    st.progress(battery.charge_pct / 100.0,
                text=f"{battery.available:,} / {battery.capacity:,} tokens "
                     f"({battery.charge_pct}%)")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Used", f"{battery.used:,}")
    c2.metric("Efficiency", f"{battery.efficiency_score:.0f}/100")
    c3.metric("Full recharge", f"{battery.recharge_hours:.0f}h")
    c4.metric("Wait for this trip",
              f"{battery.recharge_forecast_hours(needed):.0f}h")

best = engine.best_battery_for(needed)
if best:
    st.success(f"Best single battery for this trip: **{best.name}** "
               f"(efficiency {best.efficiency_score:.0f}, charge {best.charge_pct}%).")
else:
    st.warning("No single battery covers this trip — split the work across the fleet "
               "or wait for recharge.")
