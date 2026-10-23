"""Comparison table (SRS FR-05, FR-06): QAOA p=1..3 (expectation and most-probable bitstring, with and without local repair) vs classical baselines."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

from .objectives import classical_baselines, local_repair, normalised_quality, objective_vector
from .qaoa import run_qaoa_full


def compare(n: int, edges, w, objective: str = "maxcut", injection=None, lam: float = 1.0, depths=(1, 2, 3), restarts: int = 3, seed: int = 0) -> List[Dict]:
    if n > 20:
        raise ValueError("exact statevector simulation is limited to 20 qubits")
    obj = objective_vector(objective, n, edges, w, injection, lam)
    base = classical_baselines(n, edges, w, obj, kind=objective)
    rows = []
    for method, v in (("random_cut_mean", float(obj.mean())), ("greedy_mean_of_20_starts", base["greedy_mean"]), ("greedy_best_of_20_starts", base["greedy_best"]),
                      ("spectral", base["spectral"]), ("optimum_bruteforce", float(obj.max()))):
        rows.append({"objective": objective, "method": method, "quality": normalised_quality(v, obj), "qubits": n, "layers_p": "", "two_qubit_gates_cnot": "", "seconds": "", "prob_of_optimum": ""})
    for p in depths:
        r = run_qaoa_full(n, obj, p, len(edges), restarts, seed)
        fixed = local_repair(obj, r["most_probable_index"], n)
        rng = np.random.default_rng(seed + p)
        from .qaoa import qaoa_state
        probs = np.abs(qaoa_state(np.array(r["params"]), n, obj, p)) ** 2
        shots = rng.choice(len(probs), size=1000, p=probs / probs.sum())
        best_shot = float(obj[shots].max())
        for method, v in ((f"qaoa_p{p}_expectation", r["expectation"]), (f"qaoa_p{p}_most_probable", r["most_probable_value"]), (f"qaoa_p{p}_most_probable+repair", float(obj[fixed])), (f"qaoa_p{p}_best_of_1000_shots", best_shot)):
            rows.append({"objective": objective, "method": method, "quality": normalised_quality(v, obj), "qubits": n, "layers_p": p,
                         "two_qubit_gates_cnot": r["two_qubit_gates_cnot"], "seconds": round(r["seconds"], 2), "prob_of_optimum": round(r["prob_of_optimum"], 4)})
    return rows


def write_csv(rows: List[Dict], path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
