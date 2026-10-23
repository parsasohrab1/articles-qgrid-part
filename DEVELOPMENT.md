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
## Synthetic data policy
The SRS appendix proposes random synthetic grids; they may be used only as labelled test fixtures, never for the real-data results (real topology: MATPOWER case14).
