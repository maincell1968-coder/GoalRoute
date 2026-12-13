"""Token Battery Engine.

AI models are treated as batteries: each has a capacity (token quota for a
period), an available charge, a recharge time and an efficiency score.
GoalRoute plans against the *fleet*, not a single model, because in practice
a one-person project runs on several subscriptions at once.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Battery:
    """One AI model viewed as a rechargeable token battery."""

    name: str
    capacity: int
    available: int
    recharge_hours: float
    efficiency_score: float  # 0-100, quality per token

    @property
    def used(self) -> int:
        return max(0, self.capacity - self.available)

    @property
    def charge_pct(self) -> float:
        if self.capacity <= 0:
            return 0.0
        return round(100.0 * self.available / self.capacity, 1)

    @property
    def status(self) -> str:
        pct = self.charge_pct
        if pct >= 60:
            return "Ready"
        if pct >= 30:
            return "Low"
        if pct > 0:
            return "Critical"
        return "Empty"

    def recharge_forecast_hours(self, tokens_needed: int) -> float:
        """Hours until this battery alone could cover `tokens_needed`.

        Assumes linear recharge: a full charge returns over `recharge_hours`.
        Returns 0.0 when the current charge already covers the need.
        """
        deficit = tokens_needed - self.available
        if deficit <= 0 or self.capacity <= 0:
            return 0.0
        rate_per_hour = self.capacity / self.recharge_hours
        return round(deficit / rate_per_hour, 1)

    def consume(self, tokens: int) -> int:
        """Draw tokens from the battery. Returns how many were actually drawn."""
        drawn = min(max(tokens, 0), self.available)
        self.available -= drawn
        return drawn


@dataclass
class TokenBatteryEngine:
    """Fleet of model batteries with aggregate views."""

    batteries: dict[str, Battery] = field(default_factory=dict)

    @classmethod
    def from_config(cls, config: dict) -> "TokenBatteryEngine":
        return cls(
            batteries={
                name: Battery(name=name, **spec)
                for name, spec in config.get("batteries", {}).items()
            }
        )

    @classmethod
    def from_json(cls, path: str | Path) -> "TokenBatteryEngine":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            batteries={
                name: Battery(name=name, **spec) for name, spec in data.items()
            }
        )

    def save_json(self, path: str | Path) -> None:
        data = {
            name: {
                "capacity": b.capacity,
                "available": b.available,
                "recharge_hours": b.recharge_hours,
                "efficiency_score": b.efficiency_score,
            }
            for name, b in self.batteries.items()
        }
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")

    # ---- aggregate views -------------------------------------------------
    @property
    def total_capacity(self) -> int:
        return sum(b.capacity for b in self.batteries.values())

    @property
    def total_available(self) -> int:
        return sum(b.available for b in self.batteries.values())

    @property
    def total_used(self) -> int:
        return sum(b.used for b in self.batteries.values())

    @property
    def fleet_charge_pct(self) -> float:
        if self.total_capacity <= 0:
            return 0.0
        return round(100.0 * self.total_available / self.total_capacity, 1)

    @property
    def weighted_efficiency(self) -> float:
        """Efficiency weighted by available tokens (where the fuel actually is)."""
        if self.total_available <= 0:
            return 0.0
        return round(
            sum(b.efficiency_score * b.available for b in self.batteries.values())
            / self.total_available,
            1,
        )

    def best_battery_for(self, tokens_needed: int) -> Battery | None:
        """Most efficient battery that can cover the need on its own."""
        candidates = [b for b in self.batteries.values() if b.available >= tokens_needed]
        if not candidates:
            return None
        return max(candidates, key=lambda b: b.efficiency_score)

    def fleet_recharge_hours(self, tokens_needed: int) -> float:
        """Hours until the whole fleet can cover `tokens_needed` (linear model)."""
        deficit = tokens_needed - self.total_available
        if deficit <= 0:
            return 0.0
        rate = sum(
            b.capacity / b.recharge_hours
            for b in self.batteries.values()
            if b.recharge_hours > 0
        )
        return round(deficit / rate, 1) if rate > 0 else float("inf")
