"""Uninformed and informed search over (cell, energy) states, ignoring slips."""
import heapq
from itertools import count

def manhattan(g, p):
    return 2 * (abs(p[0] - g.goal[0]) + abs(p[1] - g.goal[1]))

def search(g, method):
    tick, seen, expanded = count(), set(), 0
    frontier = [(0, 0, g.start, g.battery, 0, 0)]   # priority, tie, cell, energy, cost, moves
    while frontier:
        _, _, pos, e, cost, moves = heapq.heappop(frontier)
        if pos == g.goal:
            return {"method": method, "cost": cost, "moves": moves, "expanded": expanded}
        if (pos, e) in seen:
            continue
        seen.add((pos, e))
        expanded += 1
        for a in range(4):
            n = g.move(pos, a)
            if n == pos or g.cost(n) > e:
                continue
            c, t = cost + g.cost(n), next(tick)
            priority = {"BFS": moves + 1, "DFS": -t, "UCS": c,
                        "Greedy": manhattan(g, n), "A*": c + manhattan(g, n)}[method]
            left = g.battery if g.kind(n) == "charger" else e - g.cost(n)
            heapq.heappush(frontier, (priority, t, n, left, c, moves + 1))
    return {"method": method, "cost": None, "moves": None, "expanded": expanded}

def compare(g):
    return [search(g, m) for m in ("BFS", "DFS", "UCS", "Greedy", "A*")]