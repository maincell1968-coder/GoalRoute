---
name: goalroute
description: Plan a project goal like a navigation route. Estimates complexity, planning cost (tokens spent deciding the route), execution cost, three route options (Fast/Balanced/Economic), ETA, token-battery status across AI models, and a Goal Fuel Score. Use before starting any non-trivial AI-assisted project, when choosing between models/subscriptions, or when asked "how much will this cost / how long will this take".
---

# GoalRoute

GoalRoute treats a project as a trip: the goal is the destination, tokens are
fuel, AI models are batteries. Its core idea is that **planning is not free** —
the tokens spent deciding the route are metered separately from the tokens
spent travelling it.

## When to use

- Before starting a project with AI agents, to size it and pick a route.
- When deciding whether current token quotas ("batteries") can fuel a goal.
- When comparing speed vs cost vs quality trade-offs for the same goal.
- To keep a running account of planning overhead across projects.

## How to run

From the repository root (the folder containing `config.yaml`):

```bash
pip install pyyaml          # only dependency for the CLI
python skill/goalroute/scripts/goalroute.py "Create a CRM for UPS"
python skill/goalroute/scripts/goalroute.py "Create a CRM for UPS" --json
python skill/goalroute/scripts/goalroute.py "Create a CRM for UPS" --log
```

- Default output is a human-readable route card.
- `--json` returns structured data for further agent processing.
- `--log` records the analysis in `data/burn_log.json` (Planning Burn Tracker).

For the visual dashboard:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Configuration

Edit `config.yaml` to match real subscriptions: per-model `capacity`,
`available`, `recharge_hours`, `efficiency_score`; route profiles
(time/cost factors, quality); estimator coefficients. Calibrate the
estimator coefficients against finished projects — the model is a transparent
heuristic, not a black box.

## Output contract

Every analysis reports: destination (size, complexity, signals, confidence),
planning cost breakdown (prompt analysis / reasoning / plan generation /
overhead %), three routes with duration, execution tokens, quality and ETA,
the recommended route with its reason, the Goal Fuel Score (0–100) with its
band, and fleet battery status with recharge wait.

## Guardrails

- Estimates are planning aids, not quotes: always present the confidence and
  the detected complexity signals alongside the numbers.
- If the Goal Fuel Score is below 40, recommend refuelling (wait for recharge,
  add a battery) or shrinking the goal before starting.
- Never present the planning cost as zero: if a plan was produced, it burned
  fuel, and the burn tracker should show it (`--log`).
