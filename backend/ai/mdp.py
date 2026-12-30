"""Two agents run under the same random slips: replanning A* and an MDP (value iteration)."""
from __future__ import annotations
import random
import numpy as np
from backend.engine import DIRS, GridMap

FAIL = 1000.0  # cost of running out of energy


def model(grid: GridMap):
    """Transition and reward arrays of the MDP."""
    """V[cell, energy] = least expected energy + failure penalty. Also returns success chance."""
    cols, B = grid.cols, grid.battery
    n = grid.rows * cols
    cells = [(i // cols, i % cols) for i in range(n)]
    nxt = np.zeros((4, 3, n), dtype=int)
    prob = np.zeros((4, 3, n))
    for a in range(4):
        for i, pos in enumerate(cells):
            for k, (p, q) in enumerate(grid.outcomes(pos, a)):
                nxt[a, k, i] = q[0] * cols + q[1]
                prob[a, k, i] = p
    cost = np.array([grid.cost(p) for p in cells])
    goal = np.array([p == grid.goal for p in cells])
    charger = np.array([grid.kind(p) == "charger" for p in cells])

    j = nxt[..., None]                                   # (actions, outcomes, cells, 1)
    left = np.arange(B + 1) - cost[j]                    # energy after the move
    dead, done = left < 0, goal[j] & (left >= 0)
    after = np.where(charger[j], B, np.maximum(left, 0))
    p = prob[..., None]

    return j, dead, done, after, p, np.where(dead, 0, cost[j])


def _all_q(grid, V, m=None):
    j, dead, done, after, p, paid = m or model(grid)
    future = np.where(dead, FAIL, np.where(done, 0.0, V[j, after]))
    return (p * (paid + future)).sum(axis=1)


def value_iteration(grid: GridMap, max_iters=3000, tol=1e-4):
    """V[cell, energy] = least expected energy + failure penalty. Also returns success chance."""
    n, B = grid.rows * grid.cols, grid.battery
    m = model(grid)
    j, dead, done, after, p, _ = m
    V = np.zeros((n, B + 1))
    S = np.zeros((n, B + 1))
    for it in range(1, max_iters + 1):
        Q = _all_q(grid, V, m)
        new_V = Q.min(axis=0)
        policy = Q.argmin(axis=0)
        chance = (p * np.where(dead, 0.0, np.where(done, 1.0, S[j, after]))).sum(axis=1)
        new_S = np.take_along_axis(chance, policy[None], axis=0)[0]
        diff = max(np.abs(new_V - V).max(), np.abs(new_S - S).max())
        V, S = new_V, new_S
        if diff < tol:
            break
    return Q, S, it


def simulate(grid: GridMap, choose, seed: int):
    rng = random.Random(seed)
    pos, energy, used, steps = grid.start, grid.battery, 0, []
    for _ in range(grid.rows * grid.cols * 6):
        a, why = choose(pos, energy)
        if a is None:
            return False, why, used, steps
        outs = grid.outcomes(pos, a)
        landing = rng.choices([q for _, q in outs], [p for p, _ in outs])[0]
        cost = grid.cost(landing)
        slipped = landing != grid.move(pos, a)
        if cost > energy:
            return False, "Ran out of energy.", used, steps
        used += cost
        energy -= cost
        recharged = grid.kind(landing) == "charger"
        if recharged:
            energy = grid.battery
        text = f"{why} Moved to {list(landing)} ({ {'ice': 'banana peel'}.get(grid.kind(landing), grid.kind(landing))}), spending {cost}."
        if slipped:
            text += " It SLIPPED off the intended direction."
        if recharged:
            text += " Battery refilled."
        pos = landing
        steps.append({"pos": list(pos), "action": DIRS[a][0], "slipped": slipped,
                      "energy": energy, "recharged": recharged, "explanation": text})
        if pos == grid.goal:
            return True, "Reached the goal.", used, steps
    return False, "Step limit reached.", used, steps


def result(name, algorithm, states, run):
    solved, reason, used, steps = run
    return {"name": name, "algorithm": algorithm, "solved": solved, "reason": reason,
            "energy_used": used, "states": states, "steps": steps}


def solve_astar(grid: GridMap, seed=42):
    total = 0

    def choose(pos, energy):
        nonlocal total
        path, expanded = grid.plan(pos, energy)
        total += expanded
        if not path:
            return None, "No safe route left from here."
        return path[0], (f"A* replanned from {list(pos)} with {energy} energy: "
                         f"{len(path)} moves remain, first is {DIRS[path[0]][0]}.")

    run = simulate(grid, choose, seed)
    return result("Replanning A*", "A* searches (cell, energy) states with a Manhattan-distance "
                  "heuristic. It assumes no slipping, then replans after every move.", total, run)


def solve_mdp(grid: GridMap, seed=42):
    Q, S, iters = value_iteration(grid)

    def choose(pos, energy):
        i = pos[0] * grid.cols + pos[1]
        a = int(Q[:, i, energy].argmin())
        scores = ", ".join(f"{d[0]} {Q[k, i, energy]:.1f}" for k, d in enumerate(DIRS))
        return a, (f"MDP picked {DIRS[a][0]} (lowest expected cost; {scores}). "
                   f"Estimated success chance: {S[i, energy]:.0%}.")

    run = simulate(grid, choose, seed)
    states = grid.rows * grid.cols * (grid.battery + 1)
    return result("MDP Value Iteration", "Value iteration over (cell, energy) states, using slip "
                  f"probabilities. Running empty is heavily penalised. Sweeps: {iters}.", states, run)


def policy_iteration(grid: GridMap, eval_sweeps=40, max_rounds=200):
    """Alternate policy evaluation and greedy improvement until the policy stops changing."""
    n, B = grid.rows * grid.cols, grid.battery
    cells = [divmod(i, grid.cols) for i in range(n)]
    V = np.zeros((n, B + 1))
    policy = np.zeros((n, B + 1), dtype=int)

    def choose(pos, energy):
        i = pos[0] * grid.cols + pos[1]
        a = int(policy[i, energy])
        return a, f"Policy iteration says {DIRS[a][0]} (expected cost {V[i, energy]:.1f})."

    rounds = 0
    for rounds in range(1, max_rounds + 1):
        for _ in range(eval_sweeps):
            Qs = _all_q(grid, V)
            V = np.take_along_axis(Qs, policy[None], axis=0)[0]
        Qs = _all_q(grid, V)
        better = Qs.min(axis=0) < np.take_along_axis(Qs, policy[None], axis=0)[0] - 1e-6
        if not better.any():
            break
        policy = np.where(better, Qs.argmin(axis=0), policy)
    return choose, rounds
