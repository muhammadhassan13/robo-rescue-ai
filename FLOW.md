# Flow

```mermaid
flowchart LR
  UI[Map editor] -->|tiles, battery, seed| API[server.py]
  API --> V{engine: valid and solvable?}
  V -->|no| UI
  V -->|yes| A[Agents and search in backend/ai]
  A --> S[Simulator with random slips]
  S -->|steps, explanations, heatmap| UI
  API --> G[CSP, genetic, minimax map tools]
  G -->|new map| UI
```

1. The editor sends the grid to /api/check after every edit; impossible edits are undone.
2. /api/solve trains or plans each agent, then simulates it with the same slip seed.
3. The browser replays the returned steps one at a time.
4. The hidden-floor agent uses percepts, model checking and Bayesian enumeration; it walks tile by tile with battery and slips.

## Course concept map
Agents/PEAS: README
<br>Search: search.py, engine.py
<br>CSP: csp.py
<br>Adversarial: adversarial.py
<br>Logic and probability: logic_bayes.py
<br>MDP: mdp.py
<br>Beyond course: qlearning.py, genetic.py