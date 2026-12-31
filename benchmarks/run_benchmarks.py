"""Compare every agent with the fixed shortest-path baseline over 30 slip seeds."""
import json
from pathlib import Path
from backend.engine import GridMap
from backend.ai import adversarial, csp, logic_bayes, mdp, qlearning, search

SEEDS = range(30)
HERE = Path(__file__).parent

def corridor(n=7):
    t = [["empty"] * n for _ in range(n)]
    t[3][0], t[3][n - 1] = "start", "goal"
    for c in range(1, n - 1):
        t[3][c] = "ice"
        for r in ((2, 4) if n == 7 else (1, 2, 4, 5)):
            t[r][c] = "drain"
    return t

MAPS = {"ice_corridor_7x7": (corridor(), 26),
        "ice_corridor_12x12": (corridor(12), 44),
        "random_7x7": (csp.generate(7, 7, 1), 0),
        "random_9x9": (csp.generate(9, 9, 2), 0),
        "random_12x12": (csp.generate(12, 12, 3), 0)}

def fixed_plan(g):
    """Baseline: plan once, never replan."""
    moves = iter(g.plan()[0])
    return lambda pos, e: (next(moves, None), "Fixed plan.")

def main():
    lines = ["| Map (battery) | Agent | Success | Avg energy when solved | Avg reward |", "|---|---|---|---|---|"]
    for name, (tiles, battery) in MAPS.items():
        g = GridMap(tiles, battery)
        mdp_q = mdp.value_iteration(g)[0]
        ql = qlearning.q_agent(g)[0]
        pi = mdp.policy_iteration(g)[0]
        agents = {
            "Fixed shortest path (baseline)": lambda: fixed_plan(g),
            "Replanning A*": None,
            "MDP value iteration": lambda: lambda p, e: (int(mdp_q[:, p[0] * g.cols + p[1], e].argmin()), ""),
            "MDP policy iteration": lambda: pi,
            "Expectimax": lambda: adversarial.expectimax_agent(g),
            "Q-learning": lambda: ql,
        }
        for label, make in agents.items():
            if make is None:
                runs = [mdp.solve_astar(g, s) for s in SEEDS]
                runs = [(r["solved"], "", r["energy_used"]) for r in runs]
            else:
                runs = [mdp.simulate(g, make(), s)[:3] for s in SEEDS]
            wins = [used for ok, _, used in runs if ok]
            avg = f"{sum(wins) / len(wins):.1f}" if wins else "-"
            reward = sum(-used - (0 if ok else 1000) for ok, _, used in runs) / len(runs)
            lines.append(f"| {name} ({g.battery}) | {label} | {len(wins) / len(runs):.0%} | {avg} | {reward:.0f} |")
        sample = {"tiles": tiles, "battery": g.battery, "seed": 42}
        (HERE.parent / "samples" / f"{name}.input.json").write_text(json.dumps(sample))
        out = {"search": search.compare(g), "mdp": mdp.solve_mdp(g, 42)}
        (HERE.parent / "samples" / f"{name}.output.json").write_text(json.dumps(out, indent=1))
    ex = [logic_bayes.explore(GridMap(MAPS["random_9x9"][0]), s) for s in SEEDS]
    fell = sum(bool(r["steps"]) and "collapsed" in r["steps"][-1]["explanation"] for r in ex)
    lines.append(f"\nHidden-floor explorer (random_9x9, 30 hidden layouts): reached goal "
                 f"{sum(r['solved'] for r in ex)}, fell {fell}, "
                 f"stopped without falling {30 - fell - sum(r['solved'] for r in ex)}.")
    (HERE / "RESULTS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()