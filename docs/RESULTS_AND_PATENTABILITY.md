# QGrid-Part — measured results and patentability (preliminary, NOT legal advice)
IEEE 14-bus (14 qubits, 20 lines), weighted MaxCut, ratio = cut / optimum (brute force over 2^14), `results/ieee14.json`:
| method | ratio |
|---|---|
| random bitstring (mean) | 0.579 |
| QAOA p=1 / p=2 / p=3 (COBYLA, 3 restarts, exact simulation) | 0.817 / 0.870 / 0.904 |
| spectral heuristic | 0.949 |
| greedy local search (20 starts, mean) | 0.985 |
**QAOA did not beat the classical baselines at p<=3**; it improves with depth (as expected). Only one test system and one seed; larger grids (30/57/118-bus) cannot be exactly simulated here —
**[to be measured]** (needs tensor-network/MPS simulation or hardware). The MaxCut objective maximises severed lines; real islanding wants the *minimum* weighted cut under balance/generation constraints — not modelled.
Not shown: any hardware run; noise.
## Patentability (preliminary)
QAOA for graph partitioning and for power-system problems is widely published; with no advantage found there is nothing to claim. Low. A Google Patents search was blocked (CAPTCHA) after earlier queries; full search still needed.
The honest paper contribution is the reproducible benchmark protocol + the negative/neutral result.
