# Guide for AI coding agents

## Structure
- backend/engine.py: rules, tile costs, validation, A* planner
- backend/ai/: one module per AI technique
- backend/server.py: JSON API
- frontend/index.html: whole UI
- tests/, benchmarks/, samples/

## Conventions
Python 3.10+, standard library plus NumPy. Energy is an integer (normal step = 2).
Tile rules live only in TILE_SPECS in engine.py; the UI descriptions must be kept matching.

## Constraints
Grid 5-12, one start, one goal, at most one charger. No API keys or external services.

## Before finishing a change
Run `python -m unittest` and `python -m benchmarks.run_benchmarks`. Do not edit results by hand.