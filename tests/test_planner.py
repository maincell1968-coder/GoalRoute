"""Smoke tests for the GoalRoute engines. Run: python -m pytest tests/ -q
(or plain: python tests/test_planner.py)"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import yaml

from planner import (
    GoalEstimator,
    PlanningBurnTracker,
    RouteEngine,
    TokenBatteryEngine,
    goal_fuel_score,
    recommend_route,
)

CONFIG = yaml.safe_load(
    (Path(__file__).parent.parent / "config.yaml").read_text(encoding="utf-8")
)


def test_estimator_crm_example():
    est = GoalEstimator(CONFIG).estimate("Create a CRM for UPS")
    assert 5.0 <= est.complexity <= 10.0
    assert est.size in {"Large", "Extra Large"}
    assert est.execution_tokens > 50_000
    assert est.planning.total > 0
    assert est.planning.reasoning > est.planning.prompt_analysis


def test_simple_goal_is_cheaper():
    est = GoalEstimator(CONFIG)
    small = est.estimate("Simple landing page")
    big = est.estimate("Multi-tenant SaaS platform with payments, API and mobile app")
    assert small.complexity < big.complexity
    assert small.execution_tokens < big.execution_tokens


def test_battery_engine():
    engine = TokenBatteryEngine.from_config(CONFIG)
    assert set(engine.batteries) == {"GPT", "Claude", "Gemini", "Antigravity"}
    gpt = engine.batteries["GPT"]
    assert gpt.used == gpt.capacity - gpt.available
    assert 0 <= engine.fleet_charge_pct <= 100
    assert engine.fleet_recharge_hours(10_000) == 0.0
    assert engine.fleet_recharge_hours(10_000_000) > 0


def test_routes_and_recommendation():
    est = GoalEstimator(CONFIG).estimate("Create a CRM for UPS")
    routes = RouteEngine(CONFIG).routes(est)
    assert [r.key for r in routes] == ["fast", "balanced", "economic"]
    fast, balanced, economic = routes
    assert fast.duration_days < balanced.duration_days < economic.duration_days
    assert fast.execution_tokens > balanced.execution_tokens > economic.execution_tokens

    engine = TokenBatteryEngine.from_config(CONFIG)
    best, reason = recommend_route(est, engine, routes)
    assert best in routes and reason
    score = goal_fuel_score(est, engine, best)
    assert 0 <= score <= 100


def test_burn_tracker(tmp_path=None):
    import tempfile

    path = Path(tempfile.mkdtemp()) / "burn_log.json"
    tracker = PlanningBurnTracker(path)
    est = GoalEstimator(CONFIG).estimate("Create a CRM for UPS")
    tracker.record(est)
    tracker.record(est)
    assert tracker.projects_analysed == 2
    assert tracker.total_planning_tokens == 2 * est.planning.total
    assert 0 < tracker.planning_overhead_pct < 100
    # Reload from disk: entries persist.
    assert PlanningBurnTracker(path).projects_analysed == 2


if __name__ == "__main__":
    test_estimator_crm_example()
    test_simple_goal_is_cheaper()
    test_battery_engine()
    test_routes_and_recommendation()
    test_burn_tracker()
    print("All GoalRoute tests passed.")
