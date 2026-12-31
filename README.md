# Robo Rescue: Escape the Grid

Design a map; rescue agents must reach the goal without running out of energy.

## Run

    pip install -r requirements.txt
    python -m backend.server          # open http://127.0.0.1:8000
    python -m unittest

## PEAS

Performance: reach goal, least energy. Environment: grid, hazards, charger (stochastic, discrete, single agent).
Actuators: up, right, down, left. Sensors: position and energy; tremors in hidden-floor mode.

## Concept map

| Concept                                          | File                                    |
| ------------------------------------------------ | --------------------------------------- |
| BFS, DFS, UCS, greedy, A\*, heuristic            | backend/ai/search.py, backend/engine.py |
| CSP: backtracking, MRV, LCV, forward checking    | backend/ai/csp.py                       |
| Minimax, alpha-beta, expectimax                  | backend/ai/adversarial.py               |
| Propositional model checking, Bayesian inference | backend/ai/logic_bayes.py               |
| MDP, value and policy iteration                  | backend/ai/mdp.py                       |
| Q-learning (beyond course)                       | backend/ai/qlearning.py                 |
| Genetic algorithm (beyond course)                | backend/ai/genetic.py                   |

## Problem

A rescue robot must reach a target across debris where movement is unreliable and battery is limited.

## Features

Drag-and-drop map editor, one charging station, step-by-step explanations, success heatmap,
random maps (CSP), hard maps (genetic algorithm), saboteur (minimax), hidden collapsed floors.

## Tech stack

Python, NumPy, standard-library HTTP server, HTML/CSS/JavaScript.

## Project Structure

```
rescue/
├── backend/               # Python backend
│   ├── ai/                # AI techniques, one area per module
│   │   ├── adversarial.py # Minimax saboteur and expectimax agent
│   │   ├── csp.py         # Random map generator (constraint satisfaction)
│   │   ├── genetic.py     # Challenge map generator (genetic algorithm)
│   │   ├── logic_bayes.py # Hidden floors explorer (logic and Bayesian inference)
│   │   ├── mdp.py         # Value and policy iteration, simulator
│   │   ├── qlearning.py   # Q-learning agent
│   │   └── search.py      # BFS, DFS, UCS, greedy and A* comparison
│   ├── engine.py          # Grid rules, validation and A* planner
│   └── server.py          # HTTP server and API endpoints
├── benchmarks/            # Evaluation script and results
├── frontend/              # HTML, CSS and JavaScript interface
├── samples/               # Sample inputs and outputs
├── tests/                 # Unit tests
├── .env.example           # Environment variables (none required)
├── .gitignore             # Files excluded from Git
├── AGENTS.md              # Guide for AI coding agents
├── AI_USAGE.md            # How AI tools were used
├── CONTRIBUTING.md        # Team contributions
├── DECISIONS.md           # Design decisions and trade-offs
├── FLOW.md                # System workflow and architecture diagram
├── README.md              # Project overview
├── REFLECTION.md          # Limitations and lessons learned
└── requirements.txt       # Python dependencies
```

## Evaluation

    python -m benchmarks.run_benchmarks

Results: benchmarks/RESULTS.md. Sample inputs and outputs: samples/.

## Project Team

| Member             | GitHub                                                   |
| :----------------- | :------------------------------------------------------- |
| Muhammad Hassan    | [@muhammadhassan13](https://github.com/muhammadhassan13) |
| Syed Shabih Haider | [@shabih2006](https://github.com/shabih2006)             |
