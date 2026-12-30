"""Hidden collapsed floors (Wumpus-style). The robot walks one tile at a time, with battery and
slips,
carrying 4x the normal battery because searching needs detours. Model checking proves cells safe; Bayesian inference by enumeration ranks risky ones."""
import heapq
import itertools
import random
from backend.engine import DIRS

PRIOR, LIMIT = 0.15, 18

def near(g, p):
    return {g.move(p, a) for a in range(4)} - {p}

def risks(rules, safe, frontier):
    """Exact pit probability per frontier cell. Unconnected groups of clues are independent."""
    groups = []
    for rule in rules:
        cells, members = set(rule), [rule]
        for group in [x for x in groups if x[0] & cells]:
            cells |= group[0]
            members += group[1]
            groups.remove(group)
        groups.append((cells, members))
    risk = {c: 0.0 if c in safe else PRIOR for c in frontier}
    for cells, members in groups:
        unknown = sorted(cells)[:LIMIT]          # only very large groups are approximated
        usable = [r for r in members if r <= set(unknown)]
        total, weight = 0.0, dict.fromkeys(unknown, 0.0)
        for model in itertools.product((False, True), repeat=len(unknown)):
            world = {c for c, has in zip(unknown, model) if has}
            if all(r & world for r in usable):   # this world agrees with every tremor
                w = PRIOR ** len(world) * (1 - PRIOR) ** (len(unknown) - len(world))
                total += w
                for c in world:
                    weight[c] += w
        risk.update({c: weight[c] / total for c in unknown if c in frontier})
    return risk

def walk(g, start, visited, frontier):
    """Cheapest way to every frontier cell through explored floor: {cell: (cost, first move)}."""
    queue, seen, found = [(0, start, -1)], set(), {}
    while queue:
        cost, p, first = heapq.heappop(queue)
        if p in seen:
            continue
        seen.add(p)
        if p in frontier:
            found[p] = (cost, first)
            continue
        for a in range(4):
            q = g.move(p, a)
            if q != p and (q in visited or q in frontier):
                heapq.heappush(queue, (cost + g.cost(q), q, a if first < 0 else first))
    return found

def explore(g, seed):
    layout, slips = random.Random(seed), random.Random(seed + 1)
    cells = [(r, c) for r in range(g.rows) for c in range(g.cols) if g.tiles[r][c] != "wall"]
    fixed = {g.start, g.goal, g.charger} | near(g, g.start)
    pits = {p for p in cells if p not in fixed and layout.random() < PRIOR}
    reserve = g.battery * 4
    pos, energy, used = g.start, reserve, 0
    visited, tremor, steps, target = {pos}, {}, [], None
    reason = "Step limit reached."
    for _ in range(len(cells) * 4):
        tremor[pos] = bool(near(g, pos) & pits)
        safe = set(visited)
        for v in visited:
            if not tremor[v]:
                safe |= near(g, v)                # no tremor: every neighbour is safe
        frontier = set().union(*(near(g, v) for v in visited)) - visited
        if not frontier:
            reason = "No unexplored cell can be reached."
            break
        rules = [near(g, v) - safe for v in visited if tremor[v]]
        risk = risks(rules, safe, frontier)
        routes = walk(g, pos, visited, frontier)
        if target not in frontier or risk[target] > min(risk.values()):
            target = min(routes, key=lambda c: (round(risk[c], 6), routes[c][0] + 2 *
                         (abs(c[0] - g.goal[0]) + abs(c[1] - g.goal[1])), c))
        outs = g.outcomes(pos, routes[target][1])
        landing = slips.choices([q for _, q in outs], [p for p, _ in outs])[0]
        cost = g.cost(landing)
        if cost > energy:
            reason = "Ran out of energy."
            break
        clue = "Tremor felt here." if tremor[pos] else "No tremor here."
        why = ("The next goal cell is proven safe." if risk[target] == 0
               else f"Nothing is provably safe; lowest risk is {risk[target]:.0%}.")
        slipped = landing != g.move(pos, routes[target][1])
        action = DIRS[routes[target][1]][0]
        pos, used = landing, used + cost
        energy = reserve if g.kind(pos) == "charger" else energy - cost
        fell = pos in pits
        steps.append({"pos": list(pos), "action": action, "energy": energy, "explanation":
                      f"{clue} {why} Heading to {list(target)}: moved {action}."
                      + (" It slipped." if slipped else "") + (" The floor collapsed!" if fell else "")})
        if fell:
            reason = "Fell through a collapsed floor."
            break
        visited.add(pos)
        if pos == g.goal:
            reason = "Reached the goal."
            break
    return {"name": "Logic + Bayes explorer", "algorithm": __doc__, "solved": pos == g.goal and pos not in pits,
            "reason": reason, "energy_used": used, "states": len(visited), "steps": steps}
