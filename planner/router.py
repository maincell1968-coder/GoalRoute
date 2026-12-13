"""Route Engine: three ways to reach the same destination.

Like a navigator, GoalRoute never offers a single plan. Fast trades tokens
for time, Economic trades time for tokens, Balanced is the baseline estimate.
Profiles live in config.yaml.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

from .estimator import GoalEstimate

_DEFAULT_PROFILES = {
    "fast": {"label": "Route A — Fast", "time_factor": 0.5, "cost_factor": 1.45, "quality": 80},
    "balanced": {"label": "Route B — Balanced", "time_factor": 1.0, "cost_factor": 1.0, "quality": 90},
    "economic": {"label": "Route C — Economic", "time_factor": 1.5, "cost_factor": 0.65, "quality": 70},
}


@dataclass
class Route:
    key: str
    label: str
    duration_days: float
    execution_tokens: int
    quality: float  # 0-100 expected outcome quality

    @property
    def eta(self) -> date:
        return date.today() + timedelta(days=math.ceil(self.duration_days))

    @property
    def tokens_per_day(self) -> int:
        return int(self.execution_tokens / self.duration_days) if self.duration_days else 0


class RouteEngine:
    def __init__(self, config: dict | None = None):
        self.profiles = (config or {}).get("routes", _DEFAULT_PROFILES)

    def routes(self, estimate: GoalEstimate) -> list[Route]:
        result = []
        for key in ("fast", "balanced", "economic"):
            p = self.profiles.get(key, _DEFAULT_PROFILES[key])
            result.append(
                Route(
                    key=key,
                    label=p["label"],
                    duration_days=round(estimate.duration_days * p["time_factor"], 1),
                    execution_tokens=int(estimate.execution_tokens * p["cost_factor"]),
                    quality=float(p["quality"]),
                )
            )
        return result
