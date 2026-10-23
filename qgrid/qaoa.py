"""QAOA statevector simulation returning the state, the optimised parameters, the most probable bitstring and resource counts (SRS FR-03, FR-05)."""

from __future__ import annotations

import time
from typing import Dict

import numpy as np
from scipy.optimize import minimize


def qaoa_state(params: np.ndarray, n: int, obj: np.ndarray, p: int) -> np.ndarray:
    gam, bet = params[:p], params[p:]
    psi = np.full(2 ** n, 1 / np.sqrt(2 ** n), dtype=complex)
    for g, b in zip(gam, bet):
        psi = psi * np.exp(-1j * g * obj)
        psi = psi.reshape([2] * n)
        c, s = np.cos(b), -1j * np.sin(b)
        for q in range(n):
            psi = np.moveaxis(np.tensordot(np.array([[c, s], [s, c]]), psi, axes=([1], [q])), 0, q)
        psi = psi.reshape(-1)
    return psi


def expectation(params, n, obj, p) -> float:
    psi = qaoa_state(params, n, obj, p)
    return float(np.real(np.sum(np.abs(psi) ** 2 * obj)))


def resources(n: int, n_edges: int, p: int) -> Dict[str, int]:
    """Gate counts of the standard QAOA circuit: H on all qubits, then p layers of RZZ per edge (2 CNOT + 1 RZ) and RX per qubit."""
    return {"qubits": n, "layers_p": p, "two_qubit_gates_cnot": 2 * n_edges * p, "single_qubit_gates": n + p * (n_edges + n),
            "circuit_depth_upper_bound": 1 + p * (n_edges * 3 + 1)}


def run_qaoa_full(n: int, obj: np.ndarray, p: int, n_edges: int, restarts: int = 3, seed: int = 0, maxiter: int = 200) -> Dict:
    rng = np.random.default_rng(seed)
    best = None
    t0 = time.time()
    for _ in range(restarts):
        x0 = rng.uniform(0, np.pi, 2 * p)
        r = minimize(lambda x: -expectation(x, n, obj, p), x0, method="COBYLA", options={"maxiter": maxiter})
        if best is None or -r.fun > best[0]:
            best = (-r.fun, r.x)
    psi = qaoa_state(best[1], n, obj, p)
    probs = np.abs(psi) ** 2
    top = int(np.argmax(probs))
    return {"p": p, "expectation": best[0], "params": best[1].tolist(), "most_probable_index": top, "most_probable_value": float(obj[top]),
            "prob_of_optimum": float(probs[int(np.argmax(obj))]), "seconds": time.time() - t0, **resources(n, n_edges, p)}
