# 🧭 GoalRoute

**From Goal To Completion** — a project-planning dashboard inspired by
navigation systems.

You provide a goal. GoalRoute calculates the destination profile, the
**planning cost**, the execution cost, token battery status across your AI
models, three route options, the ETA, and a **Goal Fuel Score**.

> The main innovation: GoalRoute tracks not only execution tokens, but also
> the token consumption required to create the project plan itself.
> Planning is fuel too — so it gets a meter.

| Navigation | GoalRoute |
|---|---|
| Destination | The goal |
| Fuel | Tokens |
| Batteries | AI models (GPT, Claude, Gemini, Antigravity) |
| Fuel spent deciding the route | Planning cost |
| Fuel spent travelling | Execution cost |
| Probability of arriving | Goal Fuel Score (0–100) |

## Quick start (dashboard)

```bash
git clone https://github.com/maincell1968-coder/GoalRoute.git GoalRoute
cd GoalRoute
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL Streamlit prints, type a goal (e.g. *Create a CRM for
UPS*), and read the route card: destination, planning cost, execution cost,
Goal Fuel Score, ETA and the recommended route — with the reason why.

Pages: **Dashboard** (trip at a glance + token pie), **Routes**
(Fast/Balanced/Economic compared), **Batteries** (fleet charge, efficiency,
recharge forecast).

## Quick start (agent skill / CLI)

GoalRoute ships as an agent skill in [`skill/goalroute/`](skill/goalroute/):
a `SKILL.md` plus a CLI that needs only PyYAML.

```bash
pip install pyyaml
python skill/goalroute/scripts/goalroute.py "Create a CRM for UPS"
python skill/goalroute/scripts/goalroute.py "Create a CRM for UPS" --json
python skill/goalroute/scripts/goalroute.py "Create a CRM for UPS" --log
```

`--log` records the analysis in the **Planning Burn Tracker**
(`data/burn_log.json`): total planning tokens, total execution tokens,
projects analysed, planning overhead %.

## Configuration

Everything tunable lives in [`config.yaml`](config.yaml):

- **batteries** — per-model capacity, available tokens, recharge hours,
  efficiency score. Set these to your real subscriptions.
- **routes** — time/cost factors and quality for Fast, Balanced, Economic.
- **estimator** — planning-cost and execution coefficients. Calibrate them
  against your finished projects; the estimator is a transparent heuristic,
  not a black box, and it shows which complexity signals fired.

Sample fleet data also lives in [`data/batteries.json`](data/batteries.json).

## How the Goal Fuel Score works

```
score = 100 × ( 0.40·fuel coverage + 0.20·battery health + 0.15·confidence
              + 0.15·simplicity + 0.10·duration factor )
```

The recommended route is the best quality-per-token option, with any
recharge wait priced into the comparison — arriving later because you waited
for fuel is still arriving later.

## Screenshots

**Dashboard** — the trip at a glance: destination, Goal Fuel Score, ETA,
and where the fuel goes (planning vs execution).

![GoalRoute dashboard](docs/screenshots/dashboard.png)

**Routes** — Fast, Balanced and Economic compared on time, execution
cost and quality, with the recommended route starred.

![GoalRoute routes](docs/screenshots/routes.png)

**Batteries** — every model in the fleet: charge, efficiency, recharge
time and wait for this trip.

![GoalRoute token batteries](docs/screenshots/batteries.png)

## Tests

```bash
python tests/test_planner.py        # or: python -m pytest tests/ -q
```

## Roadmap

- [ ] Calibrate estimator coefficients from real project logs
- [ ] Live battery sync from provider usage APIs
- [ ] Multi-goal trip planning (shared fuel across destinations)
- [ ] Export route card as PDF / shareable link
- [ ] Historical burn charts in the dashboard

## License

MIT — see [LICENSE](LICENSE).
