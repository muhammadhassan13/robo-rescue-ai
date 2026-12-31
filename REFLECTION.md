# Reflection

## What the results show (benchmarks/RESULTS.md, 30 seeds)

- Ice corridor 7x7: fixed path and replanning A\* succeed 23%; MDP, expectimax and Q-learning 100%.
- Ice corridor 12x12: fixed path 10%, replanning A\* 23%; MDP, expectimax and Q-learning 100%.
- Random 7x7: the fixed path succeeds 60%; all other agents 100%.
- Random 9x9 and 12x12: every planner ties with the baseline, so these maps do not test uncertainty.
- Hidden floors: 13 of 30 layouts solved, 15 falls, 2 other failures.

## Challenges

- Expectimax with a no-slip A\* evaluation needed search depth 4; depth 2 solved only 4 of 30 ice corridor runs.
- Q-learning needed more episodes, exploring starts and reward shaping to solve large maps.

## Limitations

- The MDP and expectimax are given the slip probabilities.
- Hidden floors gets 4x battery, and groups of more than 18 linked unknown cells are approximated.
- Saboteur search is one attack and one repair deep.

## Future work

- Noisy sensors in hidden floors mode, so tremor clues can sometimes be wrong.
- A deeper saboteur game with several rounds of attacks and repairs.
- You vs AI mode, comparing your energy use with the agents'.
- An expectimax evaluation function that accounts for slip risk beyond its search depth.
- A hidden floors explorer that plans with its remaining battery, so it no longer needs 4x.
- Value of information: let the robot pay energy to scan a cell before stepping on it.
- AC-3 arc consistency in the map generator, compared with forward checking.
- Benchmarks on more maps and seeds, including decision time and states explored.
- Learning curves showing how Q-learning improves with more practice runs.
- Multiple rescue targets and several robots sharing chargers.
- Obstacles that move or appear during a run, forcing agents to replan.
- Saving, loading and sharing custom maps from the app.
- A side-by-side replay of two agents on the same map.
- Obstacles that send the agent back to the starting point or revert a few recent moves when stepped on.
- Improve the user interface and make every page fully responsive across desktop, tablet and mobile screens.
- Integrate external APIs for additional features.
