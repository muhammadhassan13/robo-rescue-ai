"""CSP map generator: one wall per inner row. Backtracking with MRV, LCV and forward checking."""
import random
from backend.engine import GridMap

def ok(a, b, ra, rb, distinct):
    """Neighbouring rows: walls not even diagonal. Other rows: new column, if there are enough."""
    if abs(ra - rb) == 1:
        return abs(a - b) > 1
    return not distinct or a != b

def backtrack(domains, chosen, rng, distinct):
    if len(chosen) == len(domains):
        return chosen
    row = min((r for r in domains if r not in chosen), key=lambda r: len(domains[r]))   # MRV
    def ruled_out(v):
        return sum(not ok(v, w, row, r, distinct) for r in domains if r not in chosen and r != row for w in domains[r])
    for v in sorted(domains[row], key=lambda v: (ruled_out(v), rng.random())):          # LCV
        pruned = {r: ([v] if r == row else d if r in chosen else [w for w in d if ok(v, w, row, r, distinct)])
                  for r, d in domains.items()}                                          # forward check
        if all(pruned.values()):
            result = backtrack(pruned, {**chosen, row: v}, rng, distinct)
            if result:
                return result
    return None

def generate(rows, cols, seed):
    rng = random.Random(seed)
    for _ in range(50):
        tiles = [["empty"] * cols for _ in range(rows)]
        walls = backtrack({r: list(range(cols)) for r in range(1, rows - 1)}, {}, rng, rows - 2 <= cols)
        for r, c in walls.items():
            tiles[r][c] = "wall"
        free = [(r, c) for r in range(rows) for c in range(cols) if tiles[r][c] == "empty"][1:-1]
        picks = rng.sample(free, rows + 1)
        for i, (r, c) in enumerate(picks):
            tiles[r][c] = "charger" if i == 0 else rng.choice(["mud", "ice", "drain"])
        tiles[0][0], tiles[-1][-1] = "start", "goal"
        if GridMap(tiles).validate()[0]:
            return tiles
    raise ValueError("Could not generate a map.")