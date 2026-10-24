"""Graph repair after a partition: single-bus moves that restore generation-load balance while giving up as little of the objective as allowed."""
import numpy as np

from .classical import bits_to_index
from .problem import imbalance


def repair(assign, P, objective_vec, max_loss=0.15, max_moves=10):
    """Greedy: move the bus that reduces |imbalance| most among moves that keep the objective within `max_loss` of its value before repair."""
    z = np.array(assign, int)
    n = len(z)
    start = objective_vec[bits_to_index(z)]
    floor = start - max_loss * abs(start)
    for _ in range(max_moves):
        cur = imbalance(z, P)
        best, bi = cur, None
        for i in range(n):
            z[i] ^= 1
            if 0 < z.sum() < n and objective_vec[bits_to_index(z)] >= floor:
                v = imbalance(z, P)
                if v < best - 1e-9:
                    best, bi = v, i
            z[i] ^= 1
        if bi is None:
            break
        z[bi] ^= 1
    return z
