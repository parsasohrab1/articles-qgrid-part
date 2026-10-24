"""Classical baselines on the same objective: greedy local search and spectral bisection."""
import numpy as np

from .grid import adjacency


def bits_to_index(bits):
    return int("".join(str(int(b)) for b in bits), 2)


def greedy(n, edges, objective_vec, seed=0, restarts=10):
    """Random starts, then flip the single bus that improves the objective most until no flip helps."""
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(restarts):
        z = rng.integers(0, 2, n)
        cur = objective_vec[bits_to_index(z)]
        while True:
            gains = []
            for i in range(n):
                z[i] ^= 1
                gains.append(objective_vec[bits_to_index(z)] - cur)
                z[i] ^= 1
            i = int(np.argmax(gains))
            if gains[i] <= 1e-12:
                break
            z[i] ^= 1
            cur += gains[i]
        if best is None or cur > best[0]:
            best = (cur, z.copy())
    return best[1], float(best[0])


def spectral(n, edges, objective_vec, kind="maxcut"):
    """maxcut: signs of the eigenvector of the largest Laplacian eigenvalue. Balanced min-cut: median split of the Fiedler vector."""
    W = adjacency(n, edges)
    L = np.diag(W.sum(1)) - W
    w, v = np.linalg.eigh(L)
    if kind == "maxcut":
        z = (v[:, -1] > 0).astype(int)
    else:
        f = v[:, 1]
        z = (f > np.median(f)).astype(int)
    return z, float(objective_vec[bits_to_index(z)])
