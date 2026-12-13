# GoalRoute architecture

GoalRoute is a project-planning dashboard inspired by navigation systems.
The user provides a goal; the system calculates the destination profile,
planning cost, execution cost, token battery status, route options, ETA and
a Goal Fuel Score.

**The main innovation:** GoalRoute tracks not only execution tokens but also
the token consumption required to create the project plan itself. Planning is
fuel too, so it gets a meter.

## Concepts

| Navigation | GoalRoute |
|---|---|
| Destination | The goal |
| Fuel | Tokens |
| Batteries / tanks | AI models (GPT, Claude, Gemini, Antigravity) |
| Fuel spent deciding the route | Planning cost |
| Fuel spent travelling | Execution cost |
| Probability of arriving | Goal Fuel Score (0–100) |

## Modules

- `planner/estimator.py` — Goal Estimation Engine + Planning Cost Engine.
  Complexity is scored from recognisable signals in the goal text (product
  surface, integrations, payments, AI components, …) and every coefficient
  lives in `config.yaml`, so the heuristic can be calibrated against real,
  finished projects. Planning cost is broken into prompt analysis, reasoning
  and plan generation.
- `planner/battery.py` — Token Battery Engine. Each model has capacity,
  available charge, recharge hours and an efficiency score. Aggregate views
  cover the fleet: total charge, weighted efficiency, best battery for a
  trip, and linear recharge-wait forecasts.
- `planner/router.py` — Route Engine. Three routes per goal: Fast (time
  factor 0.5, cost 1.45×), Balanced (baseline), Economic (time 1.5×, cost
  0.65×), each with quality and ETA.
- `planner/scoring.py` — Goal Fuel Score (weighted formula: fuel coverage,
  battery health, confidence, simplicity, duration) and route recommendation
  (best quality per token, with recharge waits priced in).
- `planner/metrics.py` — Planning Burn Tracker. Persists every analysis to
  `data/burn_log.json` and reports portfolio-level planning overhead.

## Surfaces

- **Streamlit dashboard** (`app.py` + `pages/`): Dashboard, Routes, Batteries,
  with Plotly gauges, a token-consumption pie and a route-comparison chart.
- **Agent skill** (`skill/goalroute/`): `SKILL.md` plus a dependency-light CLI
  (`scripts/goalroute.py`, needs only PyYAML) so any AI agent can run an
  analysis, get JSON, and log planning burn.

## Data flow

```
goal text ──► estimator ──► estimate ──► router ──► 3 routes
                              │                        │
config.yaml ──► battery fleet ┴──► scoring ──► recommendation + fuel score
                              │
                              └──► burn tracker (data/burn_log.json)
```
