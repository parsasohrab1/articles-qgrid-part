# Business Requirements Specification (BRS)

**Product:** QGrid-Part (articles-qgrid-part)
*Reconstructed from the README, the requirements document, the TRL assessment and the tests of this repository. Not reviewed by the owner. A patent attorney must review before publication of method details.*

## 1. Business problem
Splitting a power network into two islands is a graph-partitioning problem; QAOA is proposed for such problems, but its advantage over classical methods is unclear.

## 2. Business objectives
| ID | Objective |
|----|-----------|
| BO-1 | Compare QAOA with greedy and spectral partitioning on the IEEE 14-bus network and synthetic networks |
| BO-2 | Use both a MaxCut and a balanced min-cut objective |
| BO-3 | Repair partitions to restore generation-load balance |
| BO-4 | Report resources (qubits, gates, depth) with every result |

## 3. Users and stakeholders (proposed; to be confirmed by the owner)
Power-systems researchers; quantum-algorithm researchers.

## 4. Scope
In scope: exact state-vector QAOA simulation up to 14 qubits.
Out of scope: quantum hardware, noise models, networks above 16 buses, power-flow validation.

## 5. Constraints and assumptions
- All data are synthetic or public benchmark data; the product makes no clinical, operational or regulatory claim.
- Maturity is TRL 4 (see docs/TRL.md).

## 6. Success measures (to be measured on real data)
Approximation ratio and imbalance against exact min-cut or MILP solutions on larger networks and under noise.
