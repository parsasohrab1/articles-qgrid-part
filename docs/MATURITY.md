# Maturity assessment — QGrid-Part

**Level reached: maturity level 5** — reproducible benchmark on the public IEEE 14-bus test case with measured comparisons to named classical baselines and exhaustive ground truth on 2¹⁴ assignments.

| Evidence | Status |
|----------|--------|
| Public IEEE 14-bus topology and net injections (standard MATPOWER/PSTCA case) | `grid.ieee14()` |
| One-command reproduce: `python3 run.py` → `results.json` + figures | done |
| Exact state-vector QAOA (p = 1…3), greedy, spectral, repair | `experiment.py` |
| Exhaustive optimum check on IEEE 14 MaxCut (greedy ratio 1.0) | `run.py` |
| Automated tests + CI | `pytest` — 10 tests |

**Limits:** Exact simulation only; no quantum hardware, no field SCADA/PMU deployment, no AC power-flow validation of island operability.