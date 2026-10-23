"""Objectives and classical references. Every objective vector is to be MAXIMISED (QAOA convention).

* maxcut      : weighted cut (the SRS formulation; severs as many/strong lines as possible).
* mincut_bal  : -(normalised cut weight + lambda * normalised squared island imbalance). Physically meaningful islanding: sever few/weak lines
                while each island keeps generation close to load. This is an addition to the SRS (which names MaxCut) and is labelled as such.
"""

from __future__ import annotations

import numpy as np

from .core import cut_values


def bit_matrix(n: int) -> np.ndarray:
    return ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(np.int8)


def objective_vector(kind: str, n: int, edges, w, injection=None, lam: float = 1.0) -> np.ndarray:
    cut = cut_values(n, edges, w)
    if kind == "maxcut":
        return cut
    if kind == "mincut_bal":
        if injection is None:
            raise ValueError("mincut_bal needs bus injections")
        z = bit_matrix(n).astype(float)
        scale = float(np.sum(np.abs(injection))) + 1e-9
        imb1 = (z @ injection) / scale                 # island 1 imbalance (generation - load)
        imb0 = ((1 - z) @ injection) / scale
        return -(cut / float(np.sum(w)) + lam * (imb0 ** 2 + imb1 ** 2))
    raise ValueError(f"unknown objective: {kind}")


def normalised_quality(value: float, obj: np.ndarray) -> float:
    """(value - min) / (max - min) in [0, 1] — comparable across objectives with different sign/offset; 1 = global optimum."""
    lo, hi = float(obj.min()), float(obj.max())
    return (value - lo) / (hi - lo) if hi > lo else 1.0


def bits_to_index(bits: np.ndarray) -> int:
    return int(np.sum(bits.astype(np.int64) << np.arange(len(bits))))


def local_repair(obj: np.ndarray, index: int, n: int, max_pass: int = 20) -> int:
    """Greedy single-flip hill climbing on the objective vector (the 'graph repair' step of the SRS idea, here without extra physics)."""
    cur = index
    for _ in range(max_pass):
        best, best_v = cur, obj[cur]
        for q in range(n):
            cand = cur ^ (1 << q)
            if obj[cand] > best_v + 1e-12:
                best, best_v = cand, obj[cand]
        if best == cur:
            break
        cur = best
    return cur


def classical_baselines(n: int, edges, w, obj: np.ndarray, seeds=range(20), kind: str = "maxcut") -> dict:
    """Random-start single-flip hill climbing (greedy) on the same objective, and spectral bisection by the Fiedler vector (sign split)."""
    rng_scores = []
    for s in seeds:
        start = int(np.random.default_rng(s).integers(0, 2 ** n))
        rng_scores.append(obj[local_repair(obj, start, n)])
    L = np.zeros((n, n))
    for (a, b), wi in zip(edges, w):
        L[a, a] += wi
        L[b, b] += wi
        L[a, b] -= wi
        L[b, a] -= wi
    vals, vecs = np.linalg.eigh(L)
    vec = vecs[:, -1] if kind == "maxcut" else vecs[:, 1]            # largest Laplacian eigenvector for max-cut, Fiedler vector for (balanced) min-cut
    spec_idx = bits_to_index((vec > (0 if kind == "maxcut" else np.median(vec))).astype(np.int64))
    return {"greedy_mean": float(np.mean(rng_scores)), "greedy_best": float(np.max(rng_scores)), "spectral": float(obj[spec_idx])}
