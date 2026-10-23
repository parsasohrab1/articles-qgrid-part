"""QGrid-Part: QAOA benchmark for power-network partitioning (weighted MaxCut) on real IEEE test-system topologies.

Exact statevector QAOA (numpy), brute-force optimum, and two classical baselines (greedy local search, spectral bisection).
The cost is the line-flow-weighted cut, i.e. the number/weight of tie-lines severed when splitting the grid into two islands.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
from scipy.optimize import minimize


def load_matpower_branches(path):
    """(edges, weights) from a MATPOWER case file; weight = 1/|x| (line susceptance magnitude), bus ids compressed to 0..n-1."""
    txt = Path(path).read_text()
    blk = re.search(r"mpc\.branch\s*=\s*\[(.*?)\];", txt, re.S).group(1)
    rows = [[float(v) for v in re.split(r"[\s;]+", l.strip()) if v] for l in blk.splitlines() if l.strip() and not l.strip().startswith("%")]
    ids = sorted({int(r[0]) for r in rows} | {int(r[1]) for r in rows}); idx = {b: i for i, b in enumerate(ids)}
    edges = [(idx[int(r[0])], idx[int(r[1])]) for r in rows]; w = np.array([1.0 / abs(r[3]) if r[3] else 1.0 for r in rows])
    return len(ids), edges, w / w.max()


def cut_values(n, edges, w):
    """Cut value for every bitstring (vectorised)."""
    z = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(np.int8)
    c = np.zeros(2 ** n)
    for (a, b), wi in zip(edges, w):
        c += wi * (z[:, a] != z[:, b])
    return c


def qaoa_expectation(params, n, cut, p):
    gam, bet = params[:p], params[p:]
    psi = np.full(2 ** n, 1 / np.sqrt(2 ** n), dtype=complex)
    for g, b in zip(gam, bet):
        psi = psi * np.exp(-1j * g * cut)
        psi = psi.reshape([2] * n)
        c, s = np.cos(b), -1j * np.sin(b)
        for q in range(n):                      # exp(-i b X) on each qubit
            psi = np.moveaxis(np.tensordot(np.array([[c, s], [s, c]]), psi, axes=([1], [q])), 0, q)
        psi = psi.reshape(-1)
    return float(np.real(np.sum(np.abs(psi) ** 2 * cut)))


def run_qaoa(n, cut, p, restarts=4, seed=0):
    rng = np.random.default_rng(seed); best = -1.0
    for _ in range(restarts):
        x0 = rng.uniform(0, np.pi, 2 * p)
        r = minimize(lambda x: -qaoa_expectation(x, n, cut, p), x0, method="COBYLA", options={"maxiter": 200})
        best = max(best, -r.fun)
    return best


def greedy_cut(n, edges, w, seed=0):
    rng = np.random.default_rng(seed); s = rng.integers(0, 2, n)
    adj = np.zeros((n, n))
    for (a, b), wi in zip(edges, w): adj[a, b] = adj[b, a] = wi
    for _ in range(20):
        moved = False
        for i in rng.permutation(n):
            gain = adj[i][s == s[i]].sum() - adj[i][s != s[i]].sum()
            if gain > 0: s[i] ^= 1; moved = True
        if not moved: break
    return float(sum(wi for (a, b), wi in zip(edges, w) if s[a] != s[b]))


def spectral_cut(n, edges, w):
    L = np.zeros((n, n))
    for (a, b), wi in zip(edges, w):
        L[a, a] += wi; L[b, b] += wi; L[a, b] -= wi; L[b, a] -= wi
    v = np.linalg.eigh(L)[1][:, -1]; s = (v > 0).astype(int)      # largest eigenvector heuristic for max-cut
    return float(sum(wi for (a, b), wi in zip(edges, w) if s[a] != s[b]))
