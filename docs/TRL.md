# TRL assessment – QGrid-Part

Level reached: **TRL 4 – component/subsystem validated in the laboratory (simulation).**

| Evidence | Status |
|----------|--------|
| Working prototype: graphs, cost vectors, state-vector QAOA, baselines, repair, experiment runner, CLI | done |
| Automated tests: IEEE 14 data (14 buses, 20 lines, connected, 13.4 MW losses), cut values, QAOA reaches the optimum on a single edge, normalised state and expectation below the optimum, ratio does not fall with depth, valid greedy/spectral cuts, repair reduces imbalance within the loss limit, resource counts, loader, CLI | `pytest` – 10 tests, run in CI |
| Validation against known ground truth | exhaustive search over all 2ⁿ assignments |

Gaps before TRL 5: noise models and hardware, larger networks (> 16 buses), power-flow validation of the islands, comparison with exact min-cut / MILP solvers.
