"""Goal Estimation Engine + Planning Cost Engine.

The core innovation of GoalRoute: planning is not free. Every analysis meters
the tokens spent *deciding* the route (prompt analysis, reasoning, plan
generation) separately from the tokens spent *travelling* it (execution).

The estimator is a transparent heuristic, not a black box: complexity is
scored from recognisable signals in the goal text, and every coefficient
lives in config.yaml so the model can be calibrated against real projects.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

# Signal lexicon: (keywords, complexity weight, label shown in the UI)
_SIGNALS: list[tuple[tuple[str, ...], float, str]] = [
    (("crm", "erp", "platform", "marketplace", "saas", "dashboard"), 2.2, "product surface"),
    (("api", "integration", "integrate", "webhook", "sync"), 1.4, "integrations"),
    (("auth", "login", "users", "roles", "permissions", "multi-tenant"), 1.3, "identity & access"),
    (("payment", "billing", "stripe", "subscription", "invoice"), 1.5, "payments"),
    (("database", "data model", "migration", "etl", "pipeline"), 1.2, "data layer"),
    (("mobile", "ios", "android", "app"), 1.2, "mobile client"),
    (("ai", "agent", "llm", "chatbot", "ml", "recommendation"), 1.4, "AI components"),
    (("real-time", "realtime", "chat", "notifications", "websocket"), 1.2, "real-time features"),
    (("deploy", "production", "ci/cd", "docker", "cloud", "scale"), 1.0, "production hardening"),
    (("report", "analytics", "export", "pdf"), 0.7, "reporting"),
    (("gps", "geolocation", "maps", "location"), 1.0, "geolocation"),
    (("scorecard", "booking", "calendar", "scheduling"), 0.8, "domain workflow"),
    (("landing", "website", "blog", "portfolio", "static"), 0.4, "simple web presence"),
    (("script", "automation", "bot", "scraper"), 0.6, "automation"),
    (("mvp", "prototype", "demo"), -0.8, "MVP scope"),
    (("simple", "basic", "minimal", "small"), -0.6, "declared simplicity"),
]

_SIZE_BANDS = [(3.0, "Small"), (5.5, "Medium"), (8.0, "Large"), (10.1, "Extra Large")]


@dataclass
class PlanningCost:
    """Tokens spent deciding the route, before any execution."""

    prompt_analysis: int
    reasoning: int
    plan_generation: int

    @property
    def total(self) -> int:
        return self.prompt_analysis + self.reasoning + self.plan_generation

    @property
    def burn_rate_pct(self) -> float:
        """Share of planning tokens burned on reasoning alone."""
        return round(100.0 * self.reasoning / self.total, 1) if self.total else 0.0


@dataclass
class GoalEstimate:
    goal: str
    complexity: float          # 0-10
    size: str                  # Small / Medium / Large / Extra Large
    execution_tokens: int
    duration_days: float
    confidence_pct: float
    planning: PlanningCost
    signals: list[str]         # which complexity signals fired (explainability)

    @property
    def total_tokens(self) -> int:
        return self.planning.total + self.execution_tokens

    @property
    def planning_overhead_pct(self) -> float:
        return round(100.0 * self.planning.total / self.total_tokens, 2)


class GoalEstimator:
    def __init__(self, config: dict | None = None):
        cfg = (config or {}).get("estimator", {})
        self.prompt_base = cfg.get("prompt_analysis_base", 120)
        self.reasoning_per_point = cfg.get("reasoning_per_complexity_point", 390)
        self.plan_base = cfg.get("plan_generation_base", 900)
        self.tokens_per_point = cfg.get("tokens_per_complexity_point", 17700)
        self.days_per_point = cfg.get("days_per_complexity_point", 1.7)

    def estimate(self, goal: str) -> GoalEstimate:
        text = goal.strip()
        lowered = text.lower()

        complexity = 2.5  # baseline: any real project costs something
        signals: list[str] = []
        for keywords, weight, label in _SIGNALS:
            if any(re.search(rf"\b{re.escape(k)}s?\b", lowered) for k in keywords):
                complexity += weight
                signals.append(label)

        # Implied scope: some products drag whole subsystems with them even
        # when the goal does not name them. A CRM without users, a database
        # and reports is not a CRM.
        _IMPLIED = {
            "crm": [("identity & access (implied)", 1.0),
                    ("data layer (implied)", 0.9),
                    ("reporting (implied)", 0.5)],
            "erp": [("identity & access (implied)", 1.0),
                    ("data layer (implied)", 1.0),
                    ("reporting (implied)", 0.6)],
            "marketplace": [("payments (implied)", 1.1),
                            ("identity & access (implied)", 1.0)],
            "saas": [("identity & access (implied)", 1.0),
                     ("payments (implied)", 0.8)],
        }
        for keyword, implied in _IMPLIED.items():
            if re.search(rf"\b{keyword}\b", lowered):
                for label, weight in implied:
                    complexity += weight
                    signals.append(label)

        # Built "for <Organisation>": enterprise stakeholders, approval
        # chains and integration politics are real complexity.
        if re.search(r"\bfor\s+[A-Z][A-Za-z]{1,}\b", text):
            complexity += 0.8
            signals.append("organisational client")

        # Longer, more detailed goals usually hide more scope.
        words = len(text.split())
        if words > 25:
            complexity += min(1.5, (words - 25) / 40)
            signals.append("detailed specification")

        complexity = round(max(0.5, min(10.0, complexity)), 1)
        size = next(label for limit, label in _SIZE_BANDS if complexity < limit)

        # Execution grows super-linearly with complexity: coordination and
        # rework dominate large projects.
        execution = int(self.tokens_per_point * complexity * (1 + complexity / 25))
        duration = round(self.days_per_point * complexity, 1)

        # Confidence falls as complexity rises and as the goal gets vaguer.
        confidence = 95 - complexity * 1.6 - (6 if words < 5 else 0)
        confidence = round(max(45.0, min(97.0, confidence)), 0)

        planning = PlanningCost(
            prompt_analysis=int(self.prompt_base + words * 4),
            reasoning=int(self.reasoning_per_point * complexity),
            plan_generation=int(self.plan_base + complexity * 60),
        )

        return GoalEstimate(
            goal=text,
            complexity=complexity,
            size=size,
            execution_tokens=execution,
            duration_days=duration,
            confidence_pct=confidence,
            planning=planning,
            signals=signals or ["baseline scope"],
        )
