# QGrid-Part – QAOA versus classical methods for splitting a power network into two islands

Transparent benchmark: weighted **MaxCut** (the formulation in [docs/SRS.md](docs/SRS.md)) and a **balanced min-cut** (the physically meaningful islanding objective: keep strong lines inside islands, keep generation close to load)
solved by exact state-vector **QAOA** (p = 1…3, COBYLA, random restarts), **greedy** local search and **spectral** bisection, on the **IEEE 14-bus** network (14 qubits) and synthetic networks,
with a **graph-repair** step that restores generation–load balance.

**Maturity: level 5** on the public IEEE 14-bus test case (exact simulation; no quantum hardware or field deployment). See [docs/MATURITY.md](docs/MATURITY.md). Reproduce: `python3 run.py` → `results.json` and `figures/`.

## Pipeline
| SRS | What it does | Where |
|-----|--------------|-------|
| FR-01 | Graph from an edge-list CSV (`source,target,weight`), IEEE 14-bus (weights 1/x), random networks | `grid.py` |
| FR-02 | Cost Hamiltonian as a diagonal vector for all 2ⁿ assignments (MaxCut or balanced min-cut) | `problem.py` |
| FR-03 | QAOA with depth p and COBYLA, restarts, sampling, resource counts (qubits, gates, depth bound) | `qaoa.py` |
| FR-04 | Greedy and spectral baselines | `classical.py` |
| FR-05 | Approximation ratio (expectation, or best partition) and resources | `experiment.py` |
| FR-06 | Comparison table (CSV) | `cli.py` |
| extra | Repair: single-bus moves that reduce imbalance within an allowed loss of the objective | `repair.py` |

```bash
pip install -e ".[dev]"
pytest -q
python3 run.py                                                # maturity-level-5 results.json + figures (~1 min)
qgridpart run --max-nodes 14 --restarts 10 --out results      # CSV summary (~1 min)
```
`ratio_kind = expectation` is ⟨C⟩ of the QAOA state; `partition` is the value of one concrete partition (best of 1 000 samples for `+repair`, the final answer of greedy/spectral). Ratios are normalised between the worst and the best assignment.

## Lab result (exact simulation, seed 0; not a hardware claim)
* IEEE 14-bus MaxCut: QAOA expectation ratio 0.82 / 0.88 / 0.82 for p = 1 / 2 / 3, spectral 0.95, greedy 1.00 (10 restarts find the optimum). QAOA does **not** beat greedy at this size, and p = 3 is not better than p = 2 with the capped optimiser budget (600 evaluations).
* Repair: best sampled QAOA partition imbalance 77.4 MW → 56.4 MW while the cut ratio of the repaired partition is 0.94.
* Balanced min-cut on IEEE 14: greedy and repaired QAOA reach the optimum with 6.7 MW imbalance; the spectral split has 94.4 MW.
