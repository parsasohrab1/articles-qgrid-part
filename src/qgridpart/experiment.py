import numpy as np
import pandas as pd

from . import classical, grid, problem, qaoa, repair


def run_case(name, n, edges, P, kind="maxcut", depths=(1, 2, 3), restarts=4, seed=0, balance=2.0):
    f = problem.objective(n, edges, kind, P, balance)
    opt = float(f.max())
    lo = float(f.min())                       # ratio is computed on the shifted objective so a negative objective stays in [0, 1]
    ratio = lambda v: (v - lo) / (opt - lo)
    rows = []
    zg, vg = classical.greedy(n, edges, f, seed)
    zs, vs = classical.spectral(n, edges, f, kind)
    for meth, z, v in (("greedy", zg, vg), ("spectral", zs, vs)):
        rows.append({"case": name, "kind": kind, "method": meth, "p": 0, "ratio": ratio(v), "ratio_kind": "partition", "imbalance_mw": problem.imbalance(z, P), "qubits": 0, "depth": 0, "evals": 0})
    for p in depths:
        e, x, ev = qaoa.optimise(f, n, p, restarts, seed)
        idx, prob = qaoa.sample(x, f, n, p, 1000, seed)
        z = ((idx[np.argmax(f[idx])] >> (n - 1 - np.arange(n))) & 1)
        zr = repair.repair(z, P, f)
        res = qaoa.circuit_resources(n, edges, p)
        rows.append({"case": name, "kind": kind, "method": f"qaoa_p{p}", "p": p, "ratio": ratio(e), "ratio_kind": "expectation", "imbalance_mw": problem.imbalance(z, P), "qubits": n,
                     "depth": res["depth_upper_bound"], "evals": ev, "p_optimum": float(prob[f >= opt - 1e-9].sum()), "best_sampled_ratio": ratio(float(f[idx].max()))})
        rows.append({"case": name, "kind": kind, "method": f"qaoa_p{p}+repair", "p": p, "ratio": ratio(float(f[classical.bits_to_index(zr)])), "ratio_kind": "partition",
                     "imbalance_mw": problem.imbalance(zr, P), "qubits": n, "depth": res["depth_upper_bound"], "evals": ev})
    return rows


def run(max_nodes=14, restarts=4, seed=0, depths=(1, 2, 3)):
    cases = [("synthetic-8", *grid.random_power_graph(8, 0.3, seed))]
    if max_nodes >= 14:
        cases.append(("IEEE-14", *grid.ieee14()))
    rows = []
    for name, n, edges, P in cases:
        for kind in ("maxcut", "mincut_balanced"):
            rows += run_case(name, n, edges, P, kind, depths, restarts, seed)
    return pd.DataFrame(rows)
