"""Power-network graphs: IEEE 14-bus (lines weighted by susceptance 1/x), random synthetic networks, edge-list CSV, bus net injections."""
import numpy as np
import pandas as pd

# (from, to, reactance x in p.u.) of the standard IEEE 14-bus test case; weight = 1/x. Check against your own copy of the case data.
IEEE14_LINES = [(1, 2, 0.05917), (1, 5, 0.22304), (2, 3, 0.19797), (2, 4, 0.17632), (2, 5, 0.17388), (3, 4, 0.17103), (4, 5, 0.04211),
                (4, 7, 0.20912), (4, 9, 0.55618), (5, 6, 0.25202), (6, 11, 0.19890), (6, 12, 0.25581), (6, 13, 0.13027), (7, 8, 0.17615),
                (7, 9, 0.11001), (9, 10, 0.08450), (9, 14, 0.27038), (10, 11, 0.19207), (12, 13, 0.19988), (13, 14, 0.34802)]
# net injection in MW (generation - load) of the standard case: bus 1 and 2 generate; synchronous condensers (3, 6, 8) inject no active power
IEEE14_P = [232.4, 40.0 - 21.7, -94.2, -47.8, -7.6, -11.2, 0.0, 0.0, -29.5, -9.0, -3.5, -6.1, -13.5, -14.9]


def ieee14():
    edges = [(a - 1, b - 1, 1 / x) for a, b, x in IEEE14_LINES]
    return 14, edges, np.array(IEEE14_P, float)


def random_power_graph(n=10, edge_prob=0.25, seed=42):
    """Random connected weighted graph (chain guarantees connection), weights in [1, 10]; injections sum to zero."""
    rng = np.random.default_rng(seed)
    edges, seen = [], set()
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < edge_prob:
                edges.append((i, j, float(rng.uniform(1, 10)))); seen.add((i, j))
    for i in range(n - 1):
        if (i, i + 1) not in seen:
            edges.append((i, i + 1, float(rng.uniform(1, 10))))
    p = rng.normal(0, 20, n)
    return n, sorted(edges), p - p.mean()


def load_edgelist(path):
    d = pd.read_csv(path)
    n = int(max(d["source"].max(), d["target"].max())) + 1
    return n, [(int(a), int(b), float(w)) for a, b, w in zip(d["source"], d["target"], d["weight"])], np.zeros(n)


def adjacency(n, edges):
    W = np.zeros((n, n))
    for a, b, w in edges:
        W[a, b] += w; W[b, a] += w
    return W
