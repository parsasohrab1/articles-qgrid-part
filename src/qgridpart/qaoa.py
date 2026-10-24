"""Exact state-vector QAOA (numpy only) for a diagonal cost vector, up to about 16 qubits."""
import numpy as np
from scipy.optimize import minimize


def _mixer(psi, n, beta):
    c, s = np.cos(beta), -1j * np.sin(beta)
    psi = psi.reshape([2] * n)
    for q in range(n):
        a = np.take(psi, 0, axis=q)
        b = np.take(psi, 1, axis=q)
        psi = np.stack([c * a + s * b, s * a + c * b], axis=q)
    return psi.reshape(-1)


def state(params, cost, n, p):
    g, b = params[:p], params[p:]
    psi = np.full(2 ** n, 1 / np.sqrt(2 ** n), complex)
    for k in range(p):
        psi = np.exp(-1j * g[k] * cost) * psi
        psi = _mixer(psi, n, b[k])
    return psi


def expectation(params, cost, n, p):
    prob = np.abs(state(params, cost, n, p)) ** 2
    return float(prob @ cost)


def optimise(cost, n, p, restarts=4, seed=0, maxiter=200):
    """COBYLA from several random starts; returns (best expectation, best params, number of function evaluations)."""
    rng = np.random.default_rng(seed)
    scale = np.pi / max(np.abs(cost).max(), 1e-9)
    best, evals = (-np.inf, None), 0
    for _ in range(restarts):
        x0 = np.concatenate([rng.uniform(0, scale, p), rng.uniform(0, np.pi / 2, p)])
        r = minimize(lambda x: -expectation(x, cost, n, p), x0, method="COBYLA", options={"maxiter": maxiter, "rhobeg": 0.3})
        evals += r.nfev
        if -r.fun > best[0]:
            best = (-r.fun, r.x)
    return best[0], best[1], evals


def sample(params, cost, n, p, shots=1000, seed=0):
    prob = np.abs(state(params, cost, n, p)) ** 2
    prob /= prob.sum()
    idx = np.random.default_rng(seed).choice(len(prob), size=shots, p=prob)
    return idx, prob


def circuit_resources(n, edges, p):
    """Gate counts of the standard circuit: n Hadamards, per layer one RZZ per line and one RX per qubit; depth is an upper bound with no edge colouring."""
    return {"qubits": n, "layers": p, "rzz": len(edges) * p, "rx": n * p, "depth_upper_bound": 1 + p * (len(edges) + 1)}
