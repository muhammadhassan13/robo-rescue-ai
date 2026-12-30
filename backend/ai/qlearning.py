"""Q-learning: learns from trial and error without being given the slip probabilities."""
import heapq
import random
from backend.engine import DIRS

def distances(g):
    """Cheapest energy from every cell to the goal, used only to shape rewards."""
    dist, queue = {g.goal: 0}, [(0, g.goal)]
    while queue:
        d, p = heapq.heappop(queue)
        for a in range(4):
            q = g.move(p, a)
            nd = d + g.cost(p)
            if q != p and nd < dist.get(q, 1e9):
                dist[q] = nd
                heapq.heappush(queue, (nd, q))
    return dist

def q_agent(g, episodes=20000, alpha=0.2, epsilon=0.2, seed=1):
    rng, Q = random.Random(seed), {}
    dist = distances(g)
    cells = [p for p in dist if p != g.goal]
    for n in range(episodes):
        pos, e = g.start, g.battery
        if n % 2:                      # exploring starts: practise from anywhere
            pos, e = rng.choice(cells), rng.randint(g.battery // 3, g.battery)
        for _ in range(150):
            q = Q.setdefault((pos, e), [0.0] * 4)
            a = rng.randrange(4) if rng.random() < epsilon else q.index(max(q))
            outs = g.outcomes(pos, a)
            nxt = rng.choices([n for _, n in outs], [p for p, _ in outs])[0]
            left = e - g.cost(nxt)
            after = g.battery if g.kind(nxt) == "charger" else left
            done = left < 0 or nxt == g.goal
            # potential-based shaping: progress towards the goal is rewarded at once
            reward = -1000 if left < 0 else -g.cost(nxt) + dist.get(pos, 0) - dist.get(nxt, 0)
            future = 0 if done else max(Q.get((nxt, after), [0.0] * 4))
            q[a] += alpha * (reward + future - q[a])
            if done:
                break
            pos, e = nxt, after
    def choose(pos, e):
        q = Q.get((pos, e))
        if q is None:
            return rng.randrange(4), "Q-learning never saw this state, so it moves randomly."
        a = q.index(max(q))
        return a, f"Q-learning picked {DIRS[a][0]} (learned value {q[a]:.1f})."
    return choose, len(Q)