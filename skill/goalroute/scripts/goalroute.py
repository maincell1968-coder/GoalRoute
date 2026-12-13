#!/usr/bin/env python3
"""GoalRoute CLI — the agent-skill entry point.

Usage:
    python goalroute.py "Create a CRM for UPS"
    python goalroute.py "Build a booking platform" --json
    python goalroute.py "Build a booking platform" --log   # record in burn tracker

Prints destination, planning cost, execution cost, route options, the
recommended route with its reason, ETA and the Goal Fuel Score.
Requires: PyYAML (pip install pyyaml). No network, no API keys.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# The planner package lives at the repository root, two levels above skill/.
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import yaml  # noqa: E402

from planner import (  # noqa: E402
    GoalEstimator,
    PlanningBurnTracker,
    RouteEngine,
    TokenBatteryEngine,
    goal_fuel_score,
    recommend_route,
)
from planner.scoring import score_band  # noqa: E402


def analyse(goal: str) -> dict:
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    engine = TokenBatteryEngine.from_config(config)
    estimate = GoalEstimator(config).estimate(goal)
    routes = RouteEngine(config).routes(estimate)
    recommended, reason = recommend_route(estimate, engine, routes)
    score = goal_fuel_score(estimate, engine, recommended)
    return {
        "goal": estimate.goal,
        "complexity": estimate.complexity,
        "size": estimate.size,
        "signals": estimate.signals,
        "confidence_pct": estimate.confidence_pct,
        "planning_cost": {
            "prompt_analysis": estimate.planning.prompt_analysis,
            "reasoning": estimate.planning.reasoning,
            "plan_generation": estimate.planning.plan_generation,
            "total": estimate.planning.total,
            "overhead_pct": estimate.planning_overhead_pct,
        },
        "routes": [
            {
                "key": r.key,
                "label": r.label,
                "duration_days": r.duration_days,
                "execution_tokens": r.execution_tokens,
                "quality": r.quality,
                "eta": r.eta.isoformat(),
            }
            for r in routes
        ],
        "recommended_route": recommended.key,
        "recommendation_reason": reason,
        "eta": recommended.eta.isoformat(),
        "goal_fuel_score": score,
        "score_band": score_band(score),
        "fleet": {
            "total_available": engine.total_available,
            "total_capacity": engine.total_capacity,
            "charge_pct": engine.fleet_charge_pct,
            "recharge_wait_hours": engine.fleet_recharge_hours(
                estimate.planning.total + recommended.execution_tokens
            ),
        },
        "_estimate": estimate,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="GoalRoute: plan a goal like a route.")
    parser.add_argument("goal", help="The goal to analyse, in quotes")
    parser.add_argument("--json", action="store_true", help="Machine-readable output")
    parser.add_argument("--log", action="store_true",
                        help="Record the analysis in the Planning Burn Tracker")
    args = parser.parse_args()

    result = analyse(args.goal)
    estimate = result.pop("_estimate")

    if args.log:
        tracker = PlanningBurnTracker(ROOT / "data" / "burn_log.json")
        tracker.record(estimate)
        result["burn_tracker"] = {
            "projects_analysed": tracker.projects_analysed,
            "total_planning_tokens": tracker.total_planning_tokens,
            "total_execution_tokens": tracker.total_execution_tokens,
            "planning_overhead_pct": tracker.planning_overhead_pct,
        }

    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    p = result["planning_cost"]
    print(f"🧭 GoalRoute — {result['goal']}")
    print(f"Destination: {result['size']} · complexity {result['complexity']}/10 "
          f"· confidence {result['confidence_pct']:.0f}%")
    print(f"Signals: {', '.join(result['signals'])}")
    print(f"Planning cost: {p['total']:,} tokens "
          f"(prompt {p['prompt_analysis']:,}, reasoning {p['reasoning']:,}, "
          f"plan {p['plan_generation']:,}) = {p['overhead_pct']}% overhead")
    for r in result["routes"]:
        star = " ⭐" if r["key"] == result["recommended_route"] else ""
        print(f"  {r['label']}{star}: {r['duration_days']:.0f} days · "
              f"{r['execution_tokens']:,} tokens · quality {r['quality']:.0f} · ETA {r['eta']}")
    print(f"Recommended: {result['recommendation_reason']}")
    print(f"Goal Fuel Score: {result['goal_fuel_score']}/100 — {result['score_band']}")
    f = result["fleet"]
    print(f"Fleet: {f['total_available']:,}/{f['total_capacity']:,} tokens "
          f"({f['charge_pct']}%), recharge wait {f['recharge_wait_hours']:.0f}h")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
