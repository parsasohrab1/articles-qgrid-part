# QGrid-Part — development status (branch `develop`)
First development pass from the SRS in README.md (2026-10-23).
| SRS item | Status |
|---|---|
| FR-01 edge-list CSV (source,target,weight) | done: `qgrid.graph.load_edge_list`; also MATPOWER cases with bus loads and generation (`load_matpower_case`) |
| FR-02 MaxCut Hamiltonian / cost vector | done: objective `maxcut` (SRS) and added objective `mincut_bal` (min cut + generation/load balance penalty; **an addition to the SRS**) |
| FR-03 QAOA p=1..3 with COBYLA | done: exact statevector simulation (`qgrid.qaoa`), up to 20 qubits |
| FR-04 greedy and spectral | done: random-start single-flip hill climbing and Fiedler-vector bisection (`qgrid.objectives`) |
| FR-05 approximation ratio and resources | done as normalised quality in [0,1] (1 = brute-force optimum) plus qubits, CNOT count and depth bound per circuit |
| FR-06 comparison table | done: CSV via `python -m qgrid compare --matpower data/case14.m --objective maxcut --out results/x.csv` (chart not done) |
| SRS section 4 idea: QAOA + repair | prototype: `most_probable+repair` rows use plain single-flip repair; physics-aware repair beyond the balance penalty is not implemented |
Tests: `python -m pytest tests -q` (5 pass). **First-run results on case14 have not been produced yet in this repo** (the earlier baseline is in `results/ieee14_baseline.json`: QAOA p=1/2/3 ratio 0.817/0.870/0.904 vs greedy 0.985, spectral 0.949 on MaxCut). The SRS performance target (p=3 on 14 qubits < 1 minute) is not yet measured here.
## Improvement round 2 (2026-10-23): first full runs on case14 and a fairer reading (`results/case14_maxcut.csv`, `results/case14_mincut_bal.csv`)
Baselines fixed (largest Laplacian eigenvector for MaxCut, Fiedler vector for min-cut), a 1000-shot sampling readout added, and the probability of sampling the optimum reported. Normalised quality (1 = optimum):
| method | MaxCut | min-cut with balance |
|---|---|---|
| random cut (mean) | 0.579 | 0.398 |
| spectral | 0.949 | 0.828 |
| greedy (20 random starts, mean) | 0.990 | 0.922 |
| QAOA expectation p=1 / 2 / 3 | 0.816 / 0.870 / 0.903 | 0.636 / 0.685 / 0.723 |
| QAOA probability of sampling the optimum per shot, p=1 / 2 / 3 | 0.23% / 0.72% / 1.39% | 0.23% / 0.51% / 0.91% |
| uniform random sampling, optimum per shot | 0.0061% | 0.0061% |
| QAOA best of 1000 shots | optimum at p=1..3 in this single run | optimum at p=1..3 in this single run |
| **random best of 1000 draws (control)** | **0.981 (optimum in 11.5% of 200 trials)** | **0.923 (optimum in 13% of trials)** |
**Reading:** QAOA amplifies the optimum's sampling probability about 38x (p=1) to 230x (p=3) over uniform sampling, so a 1000-shot QAOA readout finds the optimum with high probability, whereas 1000 random draws find it in only 12-13% of trials. But on this 14-qubit instance classical greedy local search reaches 0.99 on average and brute force is trivial, so **no advantage over classical methods is shown**. The earlier "QAOA < greedy" statement concerned the expectation value only; the sampling view is more favourable but still not an advantage claim. One instance; exact simulation; no noise; 1000-shot results are from one seed — **[to be measured]** on larger grids (needs MPS or hardware).
## Synthetic data policy
The SRS appendix proposes random synthetic grids; they may be used only as labelled test fixtures, never for the real-data results (real topology: MATPOWER case14).
