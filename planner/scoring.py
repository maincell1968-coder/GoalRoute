"""Goal Fuel Score + route recommendation.

Goal Fuel Score (0-100) answers one question: with the fuel on board, how
likely are we to reach the destination without stopping?

Formula (weights sum to 1.0):
    score = 100 * (
        0.40 * fuel_coverage      # available / needed, capped at 1
      + 0.20 * battery_health     # fleet charge %
      + 0.15 * confidence         # estimator confidence
      + 0.15 * (1 - complexity/10)
      + 0.10 * duration_factor    # shorter routes strand you less
    )
"""

from __future__ import annotations

from .battery import TokenBatteryEngine
from .estimator import GoalEstimate
from .router import Route


def goal_fuel_score(
    estimate: GoalEstimate, engine: TokenBatteryEngine, route: Route
) -> float:
    needed = estimate.planning.total + route.execution_tokens
    fuel_coverage = min(1.0, engine.total_available / needed) if needed else 1.0
    battery_health = engine.fleet_charge_pct / 100.0
    confidence = estimate.confidence_pct / 100.0
    simplicity = 1.0 - estimate.complexity / 10.0
    duration_factor = max(0.0, 1.0 - route.duration_days / 60.0)

    score = 100.0 * (
        0.40 * fuel_coverage
        + 0.20 * battery_health
        + 0.15 * confidence
        + 0.15 * simplicity
        + 0.10 * duration_factor
    )
    return round(max(0.0, min(100.0, score)), 1)


def score_band(score: float) -> str:
    if score >= 80:
        return "Clear road — fuel is ample"
    if score >= 60:
        return "Reachable — watch the gauge"
    if score >= 40:
        return "Tight — plan a recharge stop"
    return "Stranded risk — refuel or shrink the goal"


def recommend_route(
    estimate: GoalEstimate, engine: TokenBatteryEngine, routes: list[Route]
) -> tuple[Route, str]:
    """Pick the route with the best quality-per-token that the fleet can fuel.

    A route the batteries cannot cover is penalised by its recharge wait:
    arriving later because you waited for fuel is still arriving later.
    """
    scored: list[tuple[float, Route, float]] = []
    for route in routes:
        needed = estimate.planning.total + route.execution_tokens
        wait_hours = engine.fleet_recharge_hours(needed)
        effective_days = route.duration_days + wait_hours / 24.0
        # Quality is squared: a quality shortfall is not linear, it returns
        # as rework. Without this, the cheapest route always wins and the
        # recommendation is useless.
        value = (route.quality ** 2) / (route.execution_tokens / 1000.0)
        value /= 1.0 + effective_days / 30.0  # mild impatience
        scored.append((value, route, wait_hours))

    scored.sort(key=lambda item: item[0], reverse=True)
    best_value, best, wait = scored[0]

    needed = estimate.planning.total + best.execution_tokens
    coverage = engine.total_available / needed if needed else 1.0
    if wait == 0:
        fuel_note = f"the fleet covers it {coverage:.1f}× over with no recharge wait"
    else:
        fuel_note = f"it needs a {wait:.0f}h recharge wait, already priced into the comparison"
    reason = (
        f"{best.label} gives the best quality per token "
        f"({best.quality:.0f} quality for {best.execution_tokens:,} tokens in "
        f"{best.duration_days:.0f} days), and {fuel_note}."
    )
    return best, reason
