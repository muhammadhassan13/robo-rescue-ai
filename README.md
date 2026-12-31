# Uncertain Grid-World Rescue (C05)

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

## Evaluation

    python -m benchmarks.run_benchmarks

Results: benchmarks/RESULTS.md. Sample inputs and outputs: samples/.
