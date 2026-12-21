# Article submission content

Material for the article planned for this product. The product code on the default branch is unchanged.

| Item | Value |
|------|-------|
| Target venue | Quantum Information Processing (Springer; resubmission after EPSR-D-26-12785 decline) |
| Type | conf |
| Deadline | 2027-02-10 – طبق فهرست aggregator |
| Official page | https://www.myhuiban.com/conference/5915?lang=en-us |
| Abstract rule (EasyChair conference) | Plain-text abstract pasted into the EasyChair form; avoid formatting, special symbols and references. Typical length 150–250 words; keywords 3–6. |

## Title
QAOA for Splitting a Power Network into Two Islands: A Comparison with Greedy and Spectral Partitioning on the IEEE 14-Bus Case

## Abstract (draft)
Splitting a power network into two islands can be written as a weighted MaxCut problem on the network graph, and it has been proposed as an application of the quantum approximate optimisation algorithm (QAOA). We compare QAOA, simulated exactly with state vectors, with greedy local search and spectral bisection on the IEEE 14-bus topology (MATPOWER), reporting the approximation ratio against the best known cut together with the quantum resources used. For circuit depths p = 1, 2 and 3 QAOA expectation ratios are 0.817, 0.878 and 0.896; greedy and exhaustive search reach 1.000 and spectral partitioning 0.949 on IEEE 14-bus MaxCut. We report this as a neutral result at this network size: the quantum method does not improve on cheap classical baselines. Larger networks (30 and 57 buses) with matrix-product-state or classical-only simulation, a noise model, depths up to p = 5, a balanced min-cut objective with a generation–load constraint and hardware data are [to be measured]. The framework is provided as a transparent benchmark for power-system applications of quantum optimisation.

**Keywords:** QAOA; power system islanding; MaxCut; IEEE 14-bus; quantum optimisation

## Before submitting
1. Replace every `[bracketed]` placeholder with values the team measured; nothing marked `[to be measured]` has a result yet.
2. Patent rule: do not disclose methods covered by this product's filed claims; a patent attorney must review before submission.
3. Add author names and affiliations; confirm the abstract limits in the venue's author guidelines (the limits above are typical for the venue family).
4. Numbers are the results recorded for this venue in the page database (owner's own runs). Check them against the paper-drafts before use; anything marked [to be measured] has not been measured.
5. The Word file for the submission system is in the platform repository (`outputs/abstracts/`).
