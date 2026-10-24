"""Cost of a two-island partition. A partition is a bit string z (bit i = island of bus i; z and its complement are the same split)."""
import numpy as np


def bit_matrix(n):
    return ((np.arange(2 ** n)[:, None] >> (n - 1 - np.arange(n))) & 1).astype(np.int8)


def cut_values(n, edges):
    """Weight of the lines whose ends are in different islands, for all 2^n assignments."""
    B = bit_matrix(n)
    c = np.zeros(2 ** n)
    for a, b, w in edges:
        c += w * (B[:, a] != B[:, b])
    return c


def objective(n, edges, kind="maxcut", P=None, balance=0.0):
    """Vector to MAXIMISE. maxcut: cut weight (the SRS formulation). mincut_balanced: minus cut weight, minus balance * (imbalance of net injection)^2,
    which is the physically meaningful islanding objective (keep strong lines inside islands, keep generation close to load)."""
    cut = cut_values(n, edges)
    if kind == "maxcut":
        return cut
    B = bit_matrix(n)
    imb = (B * P[None, :]).sum(1) - (P.sum() / 2 if P is not None else 0)
    scale = max(np.abs(P).sum(), 1.0)
    return -cut - balance * (imb / scale) ** 2 * cut.max()


def imbalance(assign, P):
    """Generation minus load inside island 1 (and the opposite in island 0 when the network total is zero), in MW."""
    a = np.asarray(assign, bool)
    return float(abs(P[a].sum() - P[~a].sum()) / 2)
