# GoalRoute — pacchetto di lancio

Tutto pronto da incollare al momento della pubblicazione su GitHub.
Ordine consigliato: crea il repository → incolla descrizione e topic →
pubblica la release v0.1.0 → posta su LinkedIn → Nota su Substack il giorno dopo.

---

## 1. Descrizione del repository (campo "About")

```
Plan AI projects like a route: planning cost, execution cost, token batteries, route options, ETA and a Goal Fuel Score. Planning is fuel too — GoalRoute meters it.
```

## 2. Topic (campo "Topics", uno alla volta)

```
ai-agents
token-management
project-planning
streamlit
llm
agent-skill
productivity
python
```

## 3. Release v0.1.0 — titolo

```
GoalRoute v0.1.0 — Planning is fuel too
```

## 4. Release v0.1.0 — note

```markdown
First public release of **GoalRoute**: a project-planning dashboard inspired
by navigation systems.

You provide a goal. GoalRoute calculates:

- **Destination profile** — complexity, size, detected signals, confidence
- **Planning cost** — the tokens spent *deciding* the route (prompt analysis,
  reasoning, plan generation), metered separately for the first time
- **Execution cost** — the tokens spent *travelling* it
- **Token batteries** — GPT, Claude, Gemini, Antigravity as rechargeable
  batteries with charge, efficiency and recharge forecasts
- **Three routes** — Fast, Balanced, Economic, with time, cost, quality, ETA
- **Goal Fuel Score** — 0–100 probability of reaching the goal on current fuel
- **Planning Burn Tracker** — portfolio-level planning overhead over time

Ships as a Streamlit dashboard (`streamlit run app.py`) and as an agent skill
(`skill/goalroute/`, CLI needs only PyYAML, `--json` and `--log` supported).

Estimates are a transparent heuristic: every coefficient lives in
`config.yaml` and every analysis shows which complexity signals fired.
Calibrate it against your finished projects.
```

## 5. Post LinkedIn (bozza, voce di Stefano)

```
Ho un solo talento: fare domande. Ultimamente me ne faccio una ogni volta che
inizio un progetto con gli agenti AI: quanta benzina ho, e quanta ne brucio
solo per decidere la strada?

Perché c'è un costo che nessuno misura. Non i token per eseguire il lavoro:
quelli per pianificarlo. Le analisi, i ragionamenti, i piani rifatti tre
volte. È carburante bruciato da fermi, con il motore acceso.

Così ho costruito GoalRoute. Tratta un progetto come un viaggio: l'obiettivo
è la destinazione, i token sono il carburante, i modelli AI sono batterie.
Gli dai una meta e lui calcola il costo di pianificazione, il costo di
esecuzione, tre rotte possibili — veloce, equilibrata, economica — l'orario
di arrivo e un Goal Fuel Score: la probabilità di arrivare con la benzina
che hai a bordo.

È open source, è su GitHub, ed è anche una skill che gli agenti AI possono
usare da soli prima di partire.

Non so se servirà a qualcun altro. A me serve ogni settimana, perché lavoro
da solo con gli agenti e la domanda non è mai "si può fare?" ma "con quanta
benzina arrivo?".

Link nei commenti.
```

Nota: link GitHub nel primo commento, non nel post (LinkedIn penalizza i
link esterni nel corpo). Rispondi ai primi commenti entro un'ora.

## 6. Nota Substack (giorno dopo, più breve)

```
Ieri ho pubblicato GoalRoute, un piccolo strumento open source nato da una
domanda: quanta benzina bruciamo solo per decidere la strada, prima ancora
di partire?

Misura il costo di pianificazione dei progetti con agenti AI — quello che
nessuno conta — e lo mette accanto al costo di esecuzione, alle batterie dei
modelli e a tre rotte possibili per arrivare alla meta.

Se lavorate con gli agenti, provatelo e ditemi se i numeri tornano con la
vostra esperienza. È la calibrazione che mi interessa.
```

## 7. Checklist pubblicazione

- [ ] Repository pubblico creato, codice pushato (branch `main`)
- [ ] Descrizione e topic incollati
- [ ] Release v0.1.0 pubblicata con le note qui sopra
- [ ] Screenshot dashboard aggiunti al README (sezione Screenshots)
- [ ] Post LinkedIn pubblicato, link nel primo commento
- [ ] Nota Substack il giorno dopo
- [ ] Prima analisi vera registrata con `--log` (il burn tracker inizia a vivere)
