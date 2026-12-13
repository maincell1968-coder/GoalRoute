"""Planning Burn Tracker (bonus feature).

Every analysed project is logged to data/burn_log.json so the planning
overhead of the whole portfolio is visible over time: how much fuel went to
deciding routes versus travelling them. If planning overhead creeps up, you
are navigating more than driving.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .estimator import GoalEstimate


@dataclass
class PlanningBurnTracker:
    log_path: Path = Path("data/burn_log.json")
    entries: list[dict] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.log_path = Path(self.log_path)
        if self.log_path.exists():
            try:
                self.entries = json.loads(self.log_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self.entries = []

    def record(self, estimate: GoalEstimate) -> None:
        self.entries.append(
            {
                "goal": estimate.goal,
                "analysed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "complexity": estimate.complexity,
                "planning_tokens": estimate.planning.total,
                "execution_tokens": estimate.execution_tokens,
            }
        )
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_path.write_text(json.dumps(self.entries, indent=2), encoding="utf-8")

    @property
    def projects_analysed(self) -> int:
        return len(self.entries)

    @property
    def total_planning_tokens(self) -> int:
        return sum(e["planning_tokens"] for e in self.entries)

    @property
    def total_execution_tokens(self) -> int:
        return sum(e["execution_tokens"] for e in self.entries)

    @property
    def planning_overhead_pct(self) -> float:
        total = self.total_planning_tokens + self.total_execution_tokens
        if total == 0:
            return 0.0
        return round(100.0 * self.total_planning_tokens / total, 2)
