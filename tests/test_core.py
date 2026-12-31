import unittest
from backend.engine import GridMap
from backend.ai import adversarial, csp, genetic, logic_bayes, mdp, search


def blank(n=6):
    t = [["empty"] * n for _ in range(n)]
    t[0][0], t[-1][-1] = "start", "goal"
    return t


class CoreTests(unittest.TestCase):
    def test_optimal_searches_agree(self):
        r = {x["method"]: x for x in search.compare(GridMap(blank()))}
        self.assertEqual(r["A*"]["cost"], r["UCS"]["cost"])

    def test_blocked_map_is_rejected(self):
        t = blank()
        for row in t:
            row[3] = "wall"
        self.assertFalse(GridMap(t).validate()[0])

    def test_generators_make_solvable_maps(self):
        self.assertTrue(GridMap(csp.generate(7, 7, 3)).validate()[0])
        self.assertTrue(GridMap(genetic.evolve(blank(), 3, generations=5)).validate()[0])

    def test_agents_reach_goal_without_slips(self):
        g = GridMap(blank())
        self.assertTrue(mdp.solve_mdp(g)["solved"])
        self.assertTrue(mdp.simulate(g, mdp.policy_iteration(g)[0], 1)[0])
        self.assertTrue(mdp.simulate(g, adversarial.expectimax_agent(g), 1)[0])

    def test_random_map_works_for_every_size(self):
        for rows in range(5, 13):
            for cols in range(5, 13):
                self.assertTrue(GridMap(csp.generate(rows, cols, 0)).validate()[0])

    def test_explorer_returns_a_result(self):
        for seed in range(10):
            last = [0, 0]
            for step in logic_bayes.explore(GridMap(blank()), seed)["steps"]:
                self.assertLessEqual(abs(step["pos"][0] - last[0]) + abs(step["pos"][1] - last[1]), 1)
                last = step["pos"]

    def test_saboteur_leaves_a_solvable_map(self):
        g = GridMap(csp.generate(7, 7, 4))
        self.assertTrue(GridMap(adversarial.sabotage(g)[0], g.battery).validate()[0])


if __name__ == "__main__":
    unittest.main()
