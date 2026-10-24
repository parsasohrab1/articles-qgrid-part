import numpy as np
import pytest

from qgridpart import classical, cli, experiment, grid, problem, qaoa, repair


def test_ieee14_is_connected_with_14_buses_and_20_lines():
    n, edges, P = grid.ieee14()
    assert n == 14 and len(edges) == 20
    W = grid.adjacency(n, edges)
    reach, frontier = {0}, [0]
    while frontier:
        i = frontier.pop()
        for j in np.nonzero(W[i])[0]:
            if j not in reach:
                reach.add(j); frontier.append(j)
    assert len(reach) == 14 and abs(P.sum() - 13.4) < 0.05   # connected; generation exceeds load by the 13.4 MW of network losses of the standard case


def test_cut_values_on_triangle_and_symmetry():
    c = problem.cut_values(3, [(0, 1, 1.0), (1, 2, 2.0), (0, 2, 3.0)])
    assert c.max() == 5.0 and c[0] == 0 and np.isclose(c[0b011], c[0b100])


def test_qaoa_single_edge_reaches_optimum_at_p1():
    cost = problem.cut_values(2, [(0, 1, 1.0)])
    e, x, _ = qaoa.optimise(cost, 2, 1, restarts=6, seed=1)
    assert e == pytest.approx(1.0, abs=1e-3)


def test_qaoa_state_is_normalised_and_expectation_below_optimum():
    n, edges, _ = grid.random_power_graph(6, 0.5, 3)
    cost = problem.cut_values(n, edges)
    psi = qaoa.state(np.array([0.3, 0.4]), cost, n, 1)
    assert np.isclose(np.linalg.norm(psi), 1)
    e, _, _ = qaoa.optimise(cost, n, 2, restarts=3, seed=0)
    assert e <= cost.max() + 1e-9 and e > cost.mean()


def test_ratio_does_not_fall_with_depth():
    n, edges, _ = grid.random_power_graph(7, 0.4, 5)
    cost = problem.cut_values(n, edges)
    r = [qaoa.optimise(cost, n, p, restarts=4, seed=0)[0] / cost.max() for p in (1, 2, 3)]
    assert r[1] >= r[0] - 0.01 and r[2] >= r[1] - 0.01


def test_greedy_and_spectral_return_valid_cuts():
    n, edges, P = grid.random_power_graph(8, 0.4, 2)
    f = problem.cut_values(n, edges)
    zg, vg = classical.greedy(n, edges, f)
    zs, vs = classical.spectral(n, edges, f)
    assert len(zg) == n and 0 < vg <= f.max() + 1e-9 and 0 < vs <= f.max() + 1e-9 and vg >= 0.8 * f.max()


def test_repair_reduces_imbalance_within_allowed_loss():
    n, edges, P = grid.random_power_graph(8, 0.4, 4)
    f = problem.objective(n, edges, "maxcut")
    z, v = classical.greedy(n, edges, f)
    zr = repair.repair(z, P, f, max_loss=0.3)
    assert problem.imbalance(zr, P) <= problem.imbalance(z, P) + 1e-9
    assert f[classical.bits_to_index(zr)] >= v - 0.3 * abs(v) - 1e-9 and 0 < zr.sum() < n


def test_resources_count():
    r = qaoa.circuit_resources(14, grid.ieee14()[1], 3)
    assert r["rzz"] == 60 and r["rx"] == 42 and r["qubits"] == 14


def test_edgelist_loader(tmp_path):
    f = tmp_path / "g.csv"
    f.write_text("source,target,weight\n0,1,2.5\n1,2,1.0\n")
    n, e, P = grid.load_edgelist(f)
    assert n == 3 and e[0] == (0, 1, 2.5)


def test_cli_small(tmp_path):
    cli.main(["run", "--max-nodes", "8", "--restarts", "2", "--depths", "1", "--out", str(tmp_path)])
    assert (tmp_path / "summary.csv").exists()
