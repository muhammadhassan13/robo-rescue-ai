import json
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from backend.engine import GridMap
from backend.ai import adversarial, csp, genetic, logic_bayes, mdp, qlearning, search

FRONTEND = Path(__file__).resolve().parent.parent / "frontend" / "index.html"


def solve(grid, seed):
    Q, S, _ = mdp.value_iteration(grid)
    pi, rounds = mdp.policy_iteration(grid)
    ql, learned = qlearning.q_agent(grid)
    run = lambda choose: mdp.simulate(grid, choose, seed)
    heat = S[:, grid.battery].reshape(grid.rows, grid.cols).tolist()
    return {"agents": {
        "mdp": mdp.solve_mdp(grid, seed),
        "policy": mdp.result("Policy iteration", f"Evaluate, improve, repeat. Rounds: {rounds}.", 0, run(pi)),
        "astar": mdp.solve_astar(grid, seed),
        "expectimax": mdp.result("Expectimax", "Max nodes choose moves, chance nodes average slips.", 0,
                                 run(adversarial.expectimax_agent(grid))),
        "qlearn": mdp.result("Q-learning", f"Trained over 20000 episodes; {learned} states seen.",
                             learned, run(ql)),
        "explore": logic_bayes.explore(grid, seed),
    }, "search": search.compare(grid), "heat": heat}


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, status=200, ctype="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self._send(FRONTEND.read_bytes(), ctype="text/html")
        else:
            self._send(b'{"error":"Not found"}', 404)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 20_000:
                raise ValueError("Bad request size.")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object.")
            grid = GridMap(data.get("tiles"), int(data.get("battery") or 0))
            seed = int(data.get("seed", 42))
            if self.path == "/api/generate":
                reply = {"tiles": csp.generate(grid.rows, grid.cols, seed)}
            elif self.path == "/api/evolve":
                reply = {"tiles": genetic.evolve(grid.tiles, seed)}
            elif self.path == "/api/sabotage":
                tiles, hit, fix, cost, nodes = adversarial.sabotage(grid)
                fixed = f"Rescue team cleared {list(fix)}." if fix else "There was nothing to repair."
                reply = {"tiles": tiles, "battery": grid.battery, "note": f"Saboteur walled {list(hit)}. "
                         f"{fixed} New route cost: {cost}. Positions checked: {nodes}."}
            elif self.path in ("/api/check", "/api/solve"):
                ok, message = grid.validate()
                reply = {"solvable": ok, "message": message, "battery": grid.battery}
                if ok and self.path == "/api/solve":
                    reply.update(solve(grid, seed))
            else:
                return self._send(b'{"error":"Not found"}', 404)
        except (ValueError, TypeError) as err:
            return self._send(json.dumps({"error": str(err)}).encode(), 400)
        except Exception:                       # never drop the connection without an answer
            traceback.print_exc()
            return self._send(b'{"error":"Server error, see the terminal."}', 500)
        self._send(json.dumps(reply).encode())


if __name__ == "__main__":
    print("Rescue simulator: http://127.0.0.1:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()