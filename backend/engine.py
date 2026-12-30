"""Grid world rules. Energy is in whole units (normal step = 2), so there is no float rounding."""
from __future__ import annotations
import heapq
import math
from dataclasses import dataclass

MIN_SIZE, MAX_SIZE, MAX_BATTERY = 5, 12, 300

TILE_SPECS = {
    "empty":   {"cost": 2, "slip": 0.0},
    "wall":    {"cost": 0, "slip": 0.0},   # blocked, never entered
    "mud":     {"cost": 5, "slip": 0.05},
    "ice":     {"cost": 3, "slip": 0.30},
    "drain":   {"cost": 8, "slip": 0.10},
    "charger": {"cost": 2, "slip": 0.0},
    "start":   {"cost": 2, "slip": 0.0},
    "goal":    {"cost": 2, "slip": 0.0},
}
DIRS = [("UP", -1, 0), ("RIGHT", 0, 1), ("DOWN", 1, 0), ("LEFT", 0, -1)]


@dataclass
class GridMap:
    tiles: list
    battery: int = 0  # 0 means choose automatically

    def __post_init__(self):
        t = self.tiles
        if not (isinstance(t, list) and MIN_SIZE <= len(t) <= MAX_SIZE):
            raise ValueError(f"Rows must be {MIN_SIZE}-{MAX_SIZE}.")
        if not all(isinstance(row, list) and len(row) == len(t[0]) for row in t):
            raise ValueError("All rows must have the same length.")
        self.rows, self.cols = len(t), len(t[0])
        if not MIN_SIZE <= self.cols <= MAX_SIZE:
            raise ValueError(f"Columns must be {MIN_SIZE}-{MAX_SIZE}.")
        if any(not isinstance(k, str) or k not in TILE_SPECS for row in t for k in row):
            raise ValueError("Unknown tile type.")
        found = {k: [(r, c) for r in range(self.rows) for c in range(self.cols) if t[r][c] == k]
                 for k in ("start", "goal", "charger")}
        if len(found["start"]) != 1 or len(found["goal"]) != 1:
            raise ValueError("The map needs exactly one start and one goal.")
        if len(found["charger"]) > 1:
            raise ValueError("Only one charging station is allowed.")
        self.start, self.goal = found["start"][0], found["goal"][0]
        self.charger = found["charger"][0] if found["charger"] else None
        if not 0 <= self.battery <= MAX_BATTERY:
            raise ValueError(f"Battery must be 0-{MAX_BATTERY}.")
        if self.battery == 0:
            self.battery = self._auto_battery()

    def kind(self, pos):
        return self.tiles[pos[0]][pos[1]]

    def cost(self, pos):
        return TILE_SPECS[self.kind(pos)]["cost"]

    def move(self, pos, a):
        """Where direction a leads; walls and edges leave the robot in place."""
        r, c = pos[0] + DIRS[a][1], pos[1] + DIRS[a][2]
        if 0 <= r < self.rows and 0 <= c < self.cols and self.tiles[r][c] != "wall":
            return (r, c)
        return pos

    def outcomes(self, pos, a):
        """[(probability, landing cell)]. Slip depends on the tile being LEFT."""
        slip = TILE_SPECS[self.kind(pos)]["slip"]
        result = {}
        for d, p in ((a, 1 - slip), ((a + 1) % 4, slip / 2), ((a + 3) % 4, slip / 2)):
            if p > 0:
                nxt = self.move(pos, d)
                result[nxt] = result.get(nxt, 0) + p
        return [(p, n) for n, p in result.items()]

    def plan(self, pos=None, energy=None, battery=None):
        """A* over (cell, energy). Returns (actions or None, states expanded), ignoring slips."""
        battery = self.battery if battery is None else battery
        pos = pos or self.start
        energy = battery if energy is None else energy
        h = lambda p: 2 * (abs(p[0] - self.goal[0]) + abs(p[1] - self.goal[1]))
        frontier = [(h(pos), -energy, 0, pos, ())]
        best, expanded = {}, 0
        while frontier:
            _, neg_e, g, cur, path = heapq.heappop(frontier)
            e = -neg_e
            if cur == self.goal:
                return list(path), expanded
            if best.get(cur, -1) >= e:  # a cheaper visit already had at least this much energy
                continue
            best[cur] = e
            expanded += 1
            for a in range(4):
                nxt = self.move(cur, a)
                if nxt == cur or e < self.cost(nxt):
                    continue
                left = battery if self.kind(nxt) == "charger" else e - self.cost(nxt)
                ng = g + self.cost(nxt)
                heapq.heappush(frontier, (ng + h(nxt), -left, ng, nxt, path + (a,)))
        return None, expanded

    def _auto_battery(self):
        """Smallest workable battery (binary search) plus a 30% margin for slips."""
        lo, hi = 2, self.rows * self.cols * 8
        if self.plan(battery=hi)[0] is None:
            return 20  # goal is walled off
        while lo < hi:
            mid = (lo + hi) // 2
            if self.plan(battery=mid)[0] is None:
                lo = mid + 1
            else:
                hi = mid
        return min(MAX_BATTERY, math.ceil(lo * 1.3))

    def validate(self):
        if self.plan()[0] is None:
            return False, "No route to the goal with this battery. Remove a wall, move the charger or add battery."
        return True, f"Solvable with a battery of {self.battery}."
