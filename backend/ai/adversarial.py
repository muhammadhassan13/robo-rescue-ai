"""Minimax with alpha-beta (saboteur game) and an expectimax agent for slipping."""
from functools import lru_cache
from backend.engine import DIRS, GridMap

def route(g):
    path, _ = g.plan()
    cells, pos = [], g.start
    for a in path or []:
        pos = g.move(pos, a)
        cells.append(pos)
    return path, cells

def sabotage(g):
    """MAX walls one route cell, then MIN (rescue team) clears one wall or hazard.
    Attacks that still block the goal after the best repair are not allowed."""
    nodes = 0
    def value(tiles):
        nonlocal nodes
        nodes += 1
        h = GridMap(tiles, g.battery)
        path, cells = route(h)
        return 999 if path is None else sum(h.cost(c) for c in cells)
    def changed(tiles, cell, kind):
        t = [row[:] for row in tiles]
        t[cell[0]][cell[1]] = kind
        return t
    best, choice, repair = -1, None, None
    for cell in route(g)[1]:
        if g.kind(cell) in ("goal", "charger"):
            continue
        attacked = changed(g.tiles, cell, "wall")
        worst, answer = float("inf"), None
        repairs = [(r, c) for r, row in enumerate(attacked) for c, k in enumerate(row)
                   if k in ("wall", "mud", "ice", "drain") and (r, c) != cell]
        for fix in repairs or [None]:
            score = value(changed(attacked, fix, "empty") if fix else attacked)
            if score < worst:
                worst, answer = score, fix
            if worst <= best:          # alpha-beta cut: MAX already has something better
                break
        if best < worst < 999:
            best, choice, repair = worst, cell, answer
    if choice is None:
        raise ValueError("Nothing to sabotage on this route.")
    tiles = changed(g.tiles, choice, "wall")
    if repair:
        tiles = changed(tiles, repair, "empty")
    return tiles, choice, repair, best, nodes

def expectimax_agent(g, depth=4):
    """Max nodes pick moves, chance nodes average slips. Leaves are scored by A*."""
    cache = {}
    def evaluate(pos, e):
        if (pos, e) not in cache:
            path, _ = g.plan(pos, e)
            cost, p = 0, pos
            for a in path or []:
                p = g.move(p, a)
                cost += g.cost(p)
            cache[pos, e] = -1000 if path is None else -cost
        return cache[pos, e]
    @lru_cache(maxsize=None)
    def chance(pos, e, a, d):
        total = 0
        for p, q in g.outcomes(pos, a):
            left = e - g.cost(q)
            if left < 0:
                total += p * -1000
                continue
            after = g.battery if g.kind(q) == "charger" else left
            total += p * (-g.cost(q) + (0 if q == g.goal else best(q, after, d - 1)))
        return total
    def best(pos, e, d):
        if d == 0:
            return evaluate(pos, e)
        return max(chance(pos, e, a, d) for a in range(4))
    def choose(pos, e):
        scores = [chance(pos, e, a, depth) for a in range(4)]
        a = scores.index(max(scores))
        return a, f"Expectimax looked {depth} moves ahead and picked {DIRS[a][0]} (value {scores[a]:.1f})."
    return choose
