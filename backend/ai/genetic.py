"""Genetic algorithm that evolves hard but solvable maps."""
import random
from backend.engine import GridMap

def fitness(tiles, battery):
    g = GridMap(tiles, battery)
    path, expanded = g.plan()
    if path is None:
        return 0
    return len(path) * 2 + expanded / 10 + sum(k in ("mud", "ice", "drain") for r in tiles for k in r) / 5

def evolve(tiles, seed, generations=40, size=24):
    rng = random.Random(seed)
    rows, cols = len(tiles), len(tiles[0])
    fixed = {"start", "goal", "charger"}
    battery = rows * cols
    def mutate(t, n):
        t = [r[:] for r in t]
        for _ in range(n):
            r, c = rng.randrange(rows), rng.randrange(cols)
            if t[r][c] not in fixed:
                t[r][c] = rng.choice(["empty", "empty", "wall", "mud", "ice", "drain"])
        return t
    population = [mutate(tiles, rows) for _ in range(size)]
    for _ in range(generations):
        population.sort(key=lambda t: fitness(t, battery), reverse=True)     # selection
        parents = population[:size // 3]
        children = []
        while len(parents) + len(children) < size:
            a, b = rng.sample(parents, 2)
            cut = rng.randrange(1, rows)                                     # crossover
            child = [r[:] for r in a[:cut] + b[cut:]]
            flat = [k for r in child for k in r]
            if flat.count("start") == flat.count("goal") == 1 and flat.count("charger") <= 1:
                children.append(mutate(child, 2))
        population = parents + children
    return max(population, key=lambda t: fitness(t, battery))
